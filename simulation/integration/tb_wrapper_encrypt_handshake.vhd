library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.env.all;

entity tb_wrapper_encrypt_handshake is
end entity;

architecture sim of tb_wrapper_encrypt_handshake is
    constant PERIOD : time := 10 ns;
    constant KEY_C : std_logic_vector(127 downto 0) := x"000102030405060708090A0B0C0D0E0F";
    constant NONCE_C : std_logic_vector(127 downto 0) := x"101112131415161718191A1B1C1D1E1F";
    constant TAG_C : std_logic_vector(127 downto 0) := x"4F9C278211BEC9316BF68F46EE8B2EC6";
    signal clk : std_logic := '0';
    signal reset : std_logic := '1';
    signal to_read, to_write : std_logic := '0';
    signal address : std_logic_vector(5 downto 0) := (others => '0');
    signal data_in, data_out : std_logic_vector(7 downto 0) := (others => '0');
    signal gpio_ack, gpio_error : std_logic;
begin
    clk <= not clk after PERIOD / 2;

    dut : entity work.wrapper_encrypt_handshake
        port map (CLK => clk, RESET => reset, TO_READ => to_read,
                  TO_WRITE => to_write, ADDRESS => address, DATA_IN => data_in,
                  DATA_OUT => data_out, GPIO_ACK => gpio_ack, GPIO_ERROR => gpio_error);

    stimulus : process
        procedure write_byte(constant addr : in natural;
                             constant value : in std_logic_vector(7 downto 0)) is
        begin
            wait until falling_edge(clk);
            address <= std_logic_vector(to_unsigned(addr, 6));
            data_in <= value;
            to_write <= '1';
            wait until gpio_ack = '1' for 100 * PERIOD;
            assert gpio_ack = '1' report "WRITE ACK timeout at address " & integer'image(addr) severity failure;
            assert gpio_error = '0' report "WRITE rejected at address " & integer'image(addr) severity failure;
            wait until falling_edge(clk);
            to_write <= '0';
            wait until gpio_ack = '0' for 100 * PERIOD;
            assert gpio_ack = '0' report "WRITE ACK stuck high" severity failure;
            wait for 4 * PERIOD;
        end procedure;

        procedure read_byte(constant addr : in natural;
                            variable value : out std_logic_vector(7 downto 0)) is
        begin
            wait until falling_edge(clk);
            address <= std_logic_vector(to_unsigned(addr, 6));
            to_read <= '1';
            wait until gpio_ack = '1' for 100 * PERIOD;
            assert gpio_ack = '1' report "READ ACK timeout at address " & integer'image(addr) severity failure;
            assert gpio_error = '0' report "READ rejected at address " & integer'image(addr) severity failure;
            value := data_out;
            wait until falling_edge(clk);
            to_read <= '0';
            wait until gpio_ack = '0' for 100 * PERIOD;
            assert gpio_ack = '0' report "READ ACK stuck high" severity failure;
            wait for 4 * PERIOD;
        end procedure;

        variable b : std_logic_vector(7 downto 0);
        variable tag_read : std_logic_vector(127 downto 0);
        variable status_byte : std_logic_vector(7 downto 0);
        variable completed : boolean;
    begin
        wait for 3 * PERIOD;
        wait until falling_edge(clk);
        reset <= '0';
        wait for 3 * PERIOD;

        -- KAT Count=1: empty AD and empty plaintext; the output is only TAG.
        for i in 0 to 15 loop
            write_byte(i, KEY_C(127-8*i downto 120-8*i));
            write_byte(16+i, NONCE_C(127-8*i downto 120-8*i));
        end loop;
        write_byte(52, x"00");  -- No associated data.
        write_byte(48, x"01");  -- INIT (ACK means command accepted, not core done).

        completed := false;
        for attempt in 0 to 200 loop
            read_byte(49, status_byte);
            if status_byte(0) = '1' then
                completed := true;
                exit;
            end if;
        end loop;
        assert completed report "INIT did not finish" severity failure;

        write_byte(50, x"00");  -- 0 valid plaintext bytes.
        write_byte(51, x"02");  -- Last block, not AD.
        write_byte(48, x"02");  -- PROCESS_BLOCK.

        completed := false;
        for attempt in 0 to 200 loop
            read_byte(49, status_byte);
            if status_byte(2) = '1' then
                completed := true;
                exit;
            end if;
        end loop;
        assert completed report "ASCON transaction did not finish" severity failure;
        assert status_byte(3) = '0' report "ASCON status error" severity failure;

        for i in 0 to 15 loop
            read_byte(16+i, b);
            tag_read(127-8*i downto 120-8*i) := b;
        end loop;
        assert tag_read = TAG_C report "KAT Count=1: TAG mismatch" severity failure;
        report "INTEGRATION TEST PASSED: GPIO ACK + ASCON KAT Count=1" severity note;
        finish;
    end process;
end architecture;
