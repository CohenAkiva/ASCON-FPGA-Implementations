library ieee;
use ieee.std_logic_1164.all;

-- Stage-4 STRUCTURAL PROTOTYPE, not the final shared-register unified wrapper.
-- MODE is sampled on RESET. Change mode only while RESET=1.
-- MODE=0 encrypt; MODE=1 decrypt two-pass.
-- Each branch currently owns its own key/nonce registers and GPIO handshake.
entity ASCON_UNIFIED_WRAPPER is
  port (
    CLK, RESET, MODE, TO_READ, TO_WRITE : in std_logic;
    ADDRESS : in std_logic_vector(5 downto 0);
    DATA_IN : in std_logic_vector(7 downto 0);
    DATA_OUT : out std_logic_vector(7 downto 0);
    GPIO_ACK, GPIO_ERROR : out std_logic
  );
end entity;

architecture rtl of ASCON_UNIFIED_WRAPPER is
  signal mode_reg : std_logic := '0';
  signal enc_rd, enc_wr, dec_rd, dec_wr : std_logic;
  signal enc_data, dec_data : std_logic_vector(7 downto 0);
  signal enc_ack, enc_error, dec_ack, dec_error : std_logic;
begin
  process(CLK)
  begin
    if rising_edge(CLK) then
      if RESET='1' then mode_reg<=MODE; end if;
    end if;
  end process;

  enc_rd <= TO_READ when mode_reg='0' else '0';
  enc_wr <= TO_WRITE when mode_reg='0' else '0';
  dec_rd <= TO_READ when mode_reg='1' else '0';
  dec_wr <= TO_WRITE when mode_reg='1' else '0';

  u_encrypt : entity work.wrapper_encrypt_handshake
    port map(CLK=>CLK, RESET=>RESET, TO_READ=>enc_rd, TO_WRITE=>enc_wr,
      ADDRESS=>ADDRESS, DATA_IN=>DATA_IN, DATA_OUT=>enc_data,
      GPIO_ACK=>enc_ack, GPIO_ERROR=>enc_error);

  u_decrypt : entity work.wrapper_decrypt_two_pass
    port map(CLK=>CLK, RESET=>RESET, TO_READ=>dec_rd, TO_WRITE=>dec_wr,
      ADDRESS=>ADDRESS, DATA_IN=>DATA_IN, DATA_OUT=>dec_data,
      GPIO_ACK=>dec_ack, GPIO_ERROR=>dec_error);

  DATA_OUT <= dec_data when mode_reg='1' else enc_data;
  GPIO_ACK <= dec_ack when mode_reg='1' else enc_ack;
  GPIO_ERROR <= dec_error when mode_reg='1' else enc_error;
end architecture;
