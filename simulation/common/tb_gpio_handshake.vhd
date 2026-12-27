library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.env.all;

entity tb_gpio_handshake is
end entity;

architecture sim of tb_gpio_handshake is
    constant PERIOD : time := 10 ns;
    signal clk : std_logic := '0';
    signal reset : std_logic := '1';
    signal gpio_address : std_logic_vector(5 downto 0) := (others => '0');
    signal gpio_data_in, gpio_data_out : std_logic_vector(7 downto 0) := (others => '0');
    signal gpio_to_write, gpio_to_read, gpio_ack, gpio_error : std_logic := '0';
    signal reg_address : std_logic_vector(5 downto 0);
    signal reg_write_data, reg_read_data : std_logic_vector(7 downto 0) := (others => '0');
    signal reg_write_en, reg_read_en, reg_ready, reg_error : std_logic := '0';
    signal stored_byte : std_logic_vector(7 downto 0) := (others => '0');
    signal write_count, read_count : natural := 0;
    signal response_pending : std_logic := '0';
    signal response_is_read : std_logic := '0';
begin
    clk <= not clk after PERIOD / 2;

    dut : entity work.GPIO_HANDSHAKE
        port map (
            CLK => clk, RESET => reset,
            GPIO_ADDRESS => gpio_address, GPIO_DATA_IN => gpio_data_in,
            GPIO_TO_WRITE => gpio_to_write, GPIO_TO_READ => gpio_to_read,
            GPIO_DATA_OUT => gpio_data_out, GPIO_ACK => gpio_ack,
            GPIO_ERROR => gpio_error, REG_ADDRESS => reg_address,
            REG_WRITE_DATA => reg_write_data, REG_WRITE_EN => reg_write_en,
            REG_READ_EN => reg_read_en, REG_READ_DATA => reg_read_data,
            REG_READY => reg_ready, REG_ERROR => reg_error
        );

    -- Minimal synchronous register-interface model: accept a one-cycle
    -- pulse, then respond on the following clock with READY.
    registers_model : process(clk)
    begin
        if rising_edge(clk) then
            if reset = '1' then
                stored_byte <= (others => '0');
                write_count <= 0;
                read_count <= 0;
                reg_ready <= '0';
                reg_read_data <= (others => '0');
                reg_error <= '0';
                response_pending <= '0';
                response_is_read <= '0';
            else
                reg_ready <= response_pending;
                response_pending <= '0';
                if reg_write_en = '1' then
                    assert reg_address = "000101" report "Unexpected write address" severity failure;
                    stored_byte <= reg_write_data;
                    write_count <= write_count + 1;
                    response_pending <= '1';
                    response_is_read <= '0';
                elsif reg_read_en = '1' then
                    assert reg_address = "000101" report "Unexpected read address" severity failure;
                    reg_read_data <= stored_byte;
                    read_count <= read_count + 1;
                    response_pending <= '1';
                    response_is_read <= '1';
                end if;
            end if;
        end if;
    end process;

    stimulus : process
    begin
        wait for 3 * PERIOD;
        wait until falling_edge(clk);
        reset <= '0';
        wait until falling_edge(clk);

        -- Write 0xA5 to address 5.
        gpio_address <= "000101";
        gpio_data_in <= x"A5";
        gpio_to_write <= '1';
        wait until gpio_ack = '1' for 20 * PERIOD;
        assert gpio_ack = '1' report "WRITE: ACK timeout" severity failure;
        assert gpio_error = '0' report "WRITE: unexpected error" severity failure;
        assert stored_byte = x"A5" report "WRITE: wrong stored data" severity failure;
        assert write_count = 1 report "WRITE: expected exactly one write" severity failure;

        -- Holding the request high must not repeat the write.
        wait for 10 * PERIOD;
        assert write_count = 1 report "WRITE: duplicated while request held high" severity failure;
        gpio_to_write <= '0';
        wait until gpio_ack = '0' for 20 * PERIOD;
        assert gpio_ack = '0' report "WRITE: ACK did not drop" severity failure;
        wait for 5 * PERIOD;

        -- Read the same address.
        wait until falling_edge(clk);
        gpio_address <= "000101";
        gpio_to_read <= '1';
        wait until gpio_ack = '1' for 20 * PERIOD;
        assert gpio_ack = '1' report "READ: ACK timeout" severity failure;
        assert gpio_error = '0' report "READ: unexpected error" severity failure;
        assert gpio_data_out = x"A5" report "READ: wrong returned byte" severity failure;
        assert read_count = 1 report "READ: expected exactly one read" severity failure;
        gpio_to_read <= '0';
        wait until gpio_ack = '0' for 20 * PERIOD;
        assert gpio_ack = '0' report "READ: ACK did not drop" severity failure;
        wait for 5 * PERIOD;

        report "TEST PASSED: write, read, single access, ACK release" severity note;
        finish;
    end process;
end architecture;
