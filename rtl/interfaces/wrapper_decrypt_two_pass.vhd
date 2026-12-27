library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Stage-3 prototype. Trusted host replays identical AD and ciphertext.
-- Commands: 01 begin verify, 02 process block, 03 replay, 04 abort, 05 ack result.
-- Address: 00-0F key(write)/plaintext(read); 10-1F nonce(write);
--          20-2F input or tag(write, selected by 3E);
--          30 command, 31 status, 32 bytes, 33 flags, 34 has_ad,
--          35 result_bytes, 3E tag_bank.
entity wrapper_decrypt_two_pass is
  port (
    CLK, RESET, TO_READ, TO_WRITE : in std_logic;
    ADDRESS : in std_logic_vector(5 downto 0);
    DATA_IN : in std_logic_vector(7 downto 0);
    DATA_OUT : out std_logic_vector(7 downto 0);
    GPIO_ACK, GPIO_ERROR : out std_logic
  );
end entity;

architecture rtl of wrapper_decrypt_two_pass is
  type fsm_t is (IDLE, INIT_START, INIT_LOW, INIT_HIGH,
                 BLOCK_START, BLOCK_LOW, BLOCK_HIGH);
  signal state : fsm_t := IDLE;
  signal key_reg, nonce_reg, input_reg, tag_reg : std_logic_vector(127 downto 0) := (others=>'0');
  signal result_reg : std_logic_vector(127 downto 0) := (others=>'0');
  signal key_mask, nonce_mask, input_mask, tag_mask : std_logic_vector(15 downto 0) := (others=>'0');
  signal tag_bank, has_ad, is_ad, is_last : std_logic := '0';
  signal block_bytes, latched_bytes, result_bytes : unsigned(4 downto 0) := (others=>'0');
  signal latched_ad, latched_last : std_logic := '0';
  signal result_valid, error_flag : std_logic := '0';
  signal r_addr : std_logic_vector(5 downto 0);
  signal r_wdata, r_data : std_logic_vector(7 downto 0) := (others=>'0');
  signal r_we, r_re, r_ready, r_error : std_logic := '0';
  signal core_reset, core_start, core_ready, core_done, core_valid, core_processing : std_logic;
  signal core_data : std_logic_vector(127 downto 0);
  signal begin_tx, begin_replay, init_complete, final_complete, abort_tx : std_logic := '0';
  signal req_allowed, replay_required, plaintext_enable, pass2_active, auth_failed, tx_complete, proto_error : std_logic;
  signal pass2_latched : std_logic := '0';
  signal result_pending : std_logic := '0';
  signal core_reset_req : std_logic := '0';
begin
  u_gpio : entity work.GPIO_HANDSHAKE
    port map(CLK=>CLK, RESET=>RESET, GPIO_ADDRESS=>ADDRESS,
      GPIO_DATA_IN=>DATA_IN, GPIO_TO_WRITE=>TO_WRITE, GPIO_TO_READ=>TO_READ,
      GPIO_DATA_OUT=>DATA_OUT, GPIO_ACK=>GPIO_ACK, GPIO_ERROR=>GPIO_ERROR,
      REG_ADDRESS=>r_addr, REG_WRITE_DATA=>r_wdata, REG_WRITE_EN=>r_we,
      REG_READ_EN=>r_re, REG_READ_DATA=>r_data,
      REG_READY=>r_ready, REG_ERROR=>r_error);

  u_policy : entity work.ASCON_TWO_PASS_CONTROLLER
    port map(CLK=>CLK, RESET=>RESET, BEGIN_TX=>begin_tx,
      INIT_COMPLETE=>init_complete, FINAL_COMPLETE=>final_complete,
      TAG_VALID=>core_valid, BEGIN_REPLAY=>begin_replay, ABORT_TX=>abort_tx,
      REQUEST_ALLOWED=>req_allowed, REPLAY_REQUIRED=>replay_required,
      PLAINTEXT_ENABLE=>plaintext_enable, PASS2_ACTIVE=>pass2_active,
      AUTH_FAILED=>auth_failed, TX_COMPLETE=>tx_complete, PROTOCOL_ERROR=>proto_error);

  core_reset <= RESET or core_reset_req;
  u_core : entity work.ASCON_DECRYPT_TOP_LEVEL
    port map(CLK=>CLK, RESET=>core_reset, START=>core_start,
      KEY=>key_reg, NONCE=>nonce_reg, DATA_IN=>input_reg,
      DATA_BYTES=>latched_bytes, PROCESS_AD=>has_ad, IS_LAST=>latched_last,
      DATA_OUT=>core_data, TAG_IN=>tag_reg, TAG_VALID=>core_valid,
      READY=>core_ready, DONE=>core_done, CORE_PROCESSING=>core_processing);

  process(CLK)
    variable a : integer;
    variable status : std_logic_vector(7 downto 0);
  begin
    if rising_edge(CLK) then
      if RESET='1' then
        state<=IDLE;
        key_reg<=(others=>'0'); nonce_reg<=(others=>'0');
        input_reg<=(others=>'0'); tag_reg<=(others=>'0');
        result_reg<=(others=>'0');
        key_mask<=(others=>'0'); nonce_mask<=(others=>'0');
        input_mask<=(others=>'0'); tag_mask<=(others=>'0');
        tag_bank<='0'; has_ad<='0'; is_ad<='0'; is_last<='0';
        block_bytes<=(others=>'0'); latched_bytes<=(others=>'0');
        latched_ad<='0'; latched_last<='0';
        result_bytes<=(others=>'0'); result_valid<='0';
        error_flag<='0'; r_data<=(others=>'0');
        r_ready<='0'; r_error<='0'; core_start<='0';
        begin_tx<='0'; begin_replay<='0'; init_complete<='0';
        final_complete<='0'; abort_tx<='0'; core_reset_req<='0';
        pass2_latched<='0'; result_pending<='0';
      else
        r_ready<='0'; r_error<='0'; core_start<='0';
        begin_tx<='0'; begin_replay<='0'; init_complete<='0';
        final_complete<='0'; abort_tx<='0'; core_reset_req<='0';
        a:=to_integer(unsigned(r_addr));

        if r_re='1' then
          r_data <= (others=>'0');
          if a>=0 and a<16 then
            if result_valid='1' and plaintext_enable='1' then
              r_data<=result_reg(127-8*a downto 120-8*a);
            else
              r_error<='1';
            end if;
          elsif a=49 then
            status:=(others=>'0');
            if state=IDLE and core_ready='1' then status(0):='1'; end if;
            status(1):=result_valid and plaintext_enable;
            status(2):=tx_complete;
            status(3):=replay_required;
            status(4):=pass2_active;
            status(5):=auth_failed;
            status(6):=error_flag or proto_error;
            status(7):=core_processing;
            r_data<=status;
          elsif a=53 then
            r_data<=std_logic_vector(resize(result_bytes,8));
          else
            r_error<='1';
          end if;
          r_ready<='1';
        end if;

        if r_we='1' then
          r_ready<='1';
          if a>=0 and a<16 then
            if state=IDLE and req_allowed='0' and replay_required='0' then
              key_reg(127-8*a downto 120-8*a)<=r_wdata;
              key_mask(a)<='1';
            else r_error<='1'; end if;
          elsif a>=16 and a<32 then
            if state=IDLE and req_allowed='0' and replay_required='0' then
              nonce_reg(127-8*(a-16) downto 120-8*(a-16))<=r_wdata;
              nonce_mask(a-16)<='1';
            else r_error<='1'; end if;
          elsif a>=32 and a<48 then
            if state=IDLE and result_pending='0' then
              if tag_bank='1' then
                if req_allowed='0' and replay_required='0' then
                  tag_reg(127-8*(a-32) downto 120-8*(a-32))<=r_wdata;
                  tag_mask(a-32)<='1';
                else r_error<='1'; end if;
              else
                input_reg(127-8*(a-32) downto 120-8*(a-32))<=r_wdata;
                input_mask(a-32)<='1';
              end if;
            else r_error<='1'; end if;
          elsif a=50 then
            if state=IDLE then block_bytes<=unsigned(r_wdata(4 downto 0));
            else r_error<='1'; end if;
          elsif a=51 then
            if state=IDLE then is_ad<=r_wdata(0); is_last<=r_wdata(1);
            else r_error<='1'; end if;
          elsif a=52 then
            if state=IDLE and req_allowed='0' then has_ad<=r_wdata(0);
            else r_error<='1'; end if;
          elsif a=62 then
            if state=IDLE then tag_bank<=r_wdata(0);
            else r_error<='1'; end if;
          elsif a=48 then
            case r_wdata is
              when x"01" =>
                if state=IDLE and key_mask=x"FFFF" and nonce_mask=x"FFFF"
                    and tag_mask=x"FFFF" and core_ready='1'
                    and (replay_required='0') then
                  begin_tx<='1'; core_reset_req<='1';
                  result_valid<='0'; result_pending<='0';
                  result_reg<=(others=>'0'); error_flag<='0';
                  pass2_latched<='0'; state<=INIT_START;
                else r_error<='1'; error_flag<='1'; end if;
              when x"02" =>
                if state=IDLE and req_allowed='1' and core_ready='1'
                    and result_pending='0' and tag_bank='0'
                    and block_bytes<=to_unsigned(16,5)
                    and (block_bytes=to_unsigned(16,5) or is_last='1')
                    and (is_ad='1' or is_last='1' or block_bytes=to_unsigned(16,5)) then
                  latched_bytes<=block_bytes;
                  latched_ad<=is_ad; latched_last<=is_last;
                  result_valid<='0'; state<=BLOCK_START;
                else r_error<='1'; error_flag<='1'; end if;
              when x"03" =>
                if state=IDLE and replay_required='1' and result_pending='0' then
                  begin_replay<='1'; core_reset_req<='1';
                  pass2_latched<='1'; result_valid<='0';
                  result_reg<=(others=>'0'); state<=INIT_START;
                else r_error<='1'; error_flag<='1'; end if;
              when x"04" =>
                abort_tx<='1'; core_reset_req<='1'; state<=IDLE;
                result_valid<='0'; result_pending<='0';
                result_reg<=(others=>'0'); pass2_latched<='0';
                error_flag<='0';
              when x"05" =>
                if result_valid='1' and plaintext_enable='1' then
                  result_valid<='0'; result_pending<='0';
                  result_reg<=(others=>'0');
                else r_error<='1'; error_flag<='1'; end if;
              when others => r_error<='1'; error_flag<='1';
            end case;
          else
            r_error<='1'; error_flag<='1';
          end if;
        end if;

        case state is
          when IDLE => null;
          when INIT_START =>
            if core_ready='1' then core_start<='1'; state<=INIT_LOW; end if;
          when INIT_LOW =>
            if core_ready='0' then state<=INIT_HIGH; end if;
          when INIT_HIGH =>
            if core_ready='1' then init_complete<='1'; state<=IDLE; end if;
          when BLOCK_START =>
            if core_ready='1' then core_start<='1'; state<=BLOCK_LOW; end if;
          when BLOCK_LOW =>
            if core_ready='0' then state<=BLOCK_HIGH; end if;
          when BLOCK_HIGH =>
            if core_ready='1' then
              if latched_ad='0' and pass2_latched='1' then
                result_reg<=core_data; result_bytes<=latched_bytes;
                result_valid<='1'; result_pending<='1';
              end if;
              if core_done='1' then
                final_complete<='1';
              end if;
              state<=IDLE;
            end if;
        end case;
      end if;
    end if;
  end process;
end architecture;
