library ieee;
use ieee.std_logic_1164.all;

entity ASCON_TWO_PASS_CONTROLLER is
  port (
    CLK, RESET, BEGIN_TX, INIT_COMPLETE, FINAL_COMPLETE, TAG_VALID,
    BEGIN_REPLAY, ABORT_TX : in std_logic;
    REQUEST_ALLOWED, REPLAY_REQUIRED, PLAINTEXT_ENABLE, PASS2_ACTIVE,
    AUTH_FAILED, TX_COMPLETE, PROTOCOL_ERROR : out std_logic
  );
end entity;

architecture rtl of ASCON_TWO_PASS_CONTROLLER is
  type state_t is (IDLE, P1_INIT, P1_STREAM, WAIT_REPLAY,
                   P2_INIT, P2_STREAM, COMPLETE, FAILED);
  signal state : state_t := IDLE;
  signal err : std_logic := '0';
begin
  REQUEST_ALLOWED <= '1' when state=P1_STREAM or state=P2_STREAM else '0';
  REPLAY_REQUIRED <= '1' when state=WAIT_REPLAY else '0';
  PASS2_ACTIVE <= '1' when state=P2_STREAM else '0';
  -- Keep authorization for the final unread result in COMPLETE.
  PLAINTEXT_ENABLE <= '1' when state=P2_STREAM or state=COMPLETE else '0';
  AUTH_FAILED <= '1' when state=FAILED else '0';
  TX_COMPLETE <= '1' when state=COMPLETE else '0';
  PROTOCOL_ERROR <= err;
  process(CLK)
  begin
    if rising_edge(CLK) then
      if RESET='1' or ABORT_TX='1' then
        state <= IDLE; err <= '0';
      else
        case state is
          when IDLE =>
            if BEGIN_TX='1' then state <= P1_INIT; err <= '0'; end if;
          when P1_INIT =>
            if INIT_COMPLETE='1' then state <= P1_STREAM; end if;
          when P1_STREAM =>
            if FINAL_COMPLETE='1' then
              if TAG_VALID='1' then state <= WAIT_REPLAY;
              else state <= FAILED; end if;
            end if;
          when WAIT_REPLAY =>
            if BEGIN_REPLAY='1' then state <= P2_INIT; end if;
          when P2_INIT =>
            if INIT_COMPLETE='1' then state <= P2_STREAM; end if;
          when P2_STREAM =>
            if FINAL_COMPLETE='1' then
              if TAG_VALID='1' then state <= COMPLETE;
              else state <= FAILED; end if;
            end if;
          when COMPLETE | FAILED =>
            if BEGIN_TX='1' then state <= P1_INIT; err <= '0'; end if;
        end case;
      end if;
    end if;
  end process;
end architecture;
