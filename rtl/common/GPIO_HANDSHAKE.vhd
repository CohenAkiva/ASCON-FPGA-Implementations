library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity GPIO_HANDSHAKE is
    port (
        CLK             : in  std_logic;
        RESET           : in  std_logic;
        GPIO_ADDRESS    : in  std_logic_vector(5 downto 0);
        GPIO_DATA_IN    : in  std_logic_vector(7 downto 0);
        GPIO_TO_WRITE   : in  std_logic;
        GPIO_TO_READ    : in  std_logic;
        GPIO_DATA_OUT   : out std_logic_vector(7 downto 0);
        GPIO_ACK        : out std_logic;
        GPIO_ERROR      : out std_logic;
        REG_ADDRESS     : out std_logic_vector(5 downto 0);
        REG_WRITE_DATA  : out std_logic_vector(7 downto 0);
        REG_WRITE_EN    : out std_logic;
        REG_READ_EN     : out std_logic;
        REG_READ_DATA   : in  std_logic_vector(7 downto 0);
        REG_READY       : in  std_logic;
        REG_ERROR       : in  std_logic
    );
end entity GPIO_HANDSHAKE;

architecture RTL of GPIO_HANDSHAKE is
    type state_t is (IDLE, CAPTURE, DO_ACCESS, WAIT_RESULT, ACK_HIGH, WAIT_RELEASE);
    signal state : state_t := IDLE;

    signal write_sync1, write_sync2 : std_logic := '0';
    signal read_sync1, read_sync2   : std_logic := '0';
    attribute ASYNC_REG : string;
    attribute ASYNC_REG of write_sync1 : signal is "TRUE";
    attribute ASYNC_REG of write_sync2 : signal is "TRUE";
    attribute ASYNC_REG of read_sync1  : signal is "TRUE";
    attribute ASYNC_REG of read_sync2  : signal is "TRUE";

    signal address_reg    : std_logic_vector(5 downto 0) := (others => '0');
    signal write_data_reg : std_logic_vector(7 downto 0) := (others => '0');
    signal read_data_reg  : std_logic_vector(7 downto 0) := (others => '0');
    signal error_reg      : std_logic := '0';
    signal is_write       : std_logic := '0';
    signal ack_reg        : std_logic := '0';
begin
    REG_ADDRESS    <= address_reg;
    REG_WRITE_DATA <= write_data_reg;
    GPIO_DATA_OUT  <= read_data_reg;
    GPIO_ACK       <= ack_reg;
    GPIO_ERROR     <= error_reg;

    -- One-clock request pulses. The register interface accepts a request
    -- on this edge and returns REG_READY later (not on the same edge).
    REG_WRITE_EN <= '1' when state = DO_ACCESS and is_write = '1' else '0';
    REG_READ_EN  <= '1' when state = DO_ACCESS and is_write = '0' else '0';

    process(CLK)
    begin
        if rising_edge(CLK) then
            if RESET = '1' then
                write_sync1 <= '0';
                write_sync2 <= '0';
                read_sync1  <= '0';
                read_sync2  <= '0';
            else
                write_sync1 <= GPIO_TO_WRITE;
                write_sync2 <= write_sync1;
                read_sync1  <= GPIO_TO_READ;
                read_sync2  <= read_sync1;
            end if;
        end if;
    end process;

    process(CLK)
    begin
        if rising_edge(CLK) then
            if RESET = '1' then
                state          <= IDLE;
                address_reg    <= (others => '0');
                write_data_reg <= (others => '0');
                read_data_reg  <= (others => '0');
                error_reg      <= '0';
                is_write       <= '0';
                ack_reg        <= '0';
            else
                case state is
                    when IDLE =>
                        ack_reg   <= '0';
                        error_reg <= '0';
                        if write_sync2 = '1' or read_sync2 = '1' then
                            state <= CAPTURE;
                        end if;

                    when CAPTURE =>
                        -- The Pi must hold ADDRESS and DATA_IN stable
                        -- before raising a request and until ACK.
                        if write_sync2 = '1' and read_sync2 = '1' then
                            error_reg <= '1';
                            ack_reg   <= '1';
                            state     <= ACK_HIGH;
                        elsif write_sync2 = '1' then
                            address_reg    <= GPIO_ADDRESS;
                            write_data_reg <= GPIO_DATA_IN;
                            is_write       <= '1';
                            state          <= DO_ACCESS;
                        elsif read_sync2 = '1' then
                            address_reg <= GPIO_ADDRESS;
                            is_write    <= '0';
                            state       <= DO_ACCESS;
                        else
                            state <= IDLE;
                        end if;

                    when DO_ACCESS =>
                        -- REG_WRITE_EN / REG_READ_EN pulse once here.
                        state <= WAIT_RESULT;

                    when WAIT_RESULT =>
                        if REG_READY = '1' then
                            error_reg <= REG_ERROR;
                            if is_write = '0' then
                                read_data_reg <= REG_READ_DATA;
                            end if;
                            ack_reg <= '1';
                            state   <= ACK_HIGH;
                        end if;

                    when ACK_HIGH =>
                        if write_sync2 = '0' and read_sync2 = '0' then
                            ack_reg <= '0';
                            state   <= WAIT_RELEASE;
                        end if;

                    when WAIT_RELEASE =>
                        -- Require a fully released request before rearming.
                        if write_sync2 = '0' and read_sync2 = '0' then
                            state <= IDLE;
                        end if;
                end case;
            end if;
        end if;
    end process;
end architecture RTL;
