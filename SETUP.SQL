CREATE TABLE IF NOT EXISTS  CUSTOMERS(
    CUSTOMER_ID INTEGER PRIMARY KEY,
    CUSTOMER_NAME VARCHAR(50) NOT NULL,
    EMAIL VARCHAR(100),
    BALANCE DECIMAL (9,2) NOT NULL
);
insert or ignore into CUSTOMERS
values (1001, 'Yohi', 'yohi@bank.com', 5000.00),
       (1002, 'Khan', 'Khan@bank.com', 7000.00),
       (1003, 'Jill', 'jill@bank.com',9000.00); 