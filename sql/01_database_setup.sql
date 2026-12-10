-- MySQL 8. Run in a new, explicitly selected schema; no destructive DDL.
CREATE TABLE customers (
    customer_id CHAR(32) PRIMARY KEY,
    customer_unique_id CHAR(32) NOT NULL,
    customer_zip_code_prefix VARCHAR(5), customer_city VARCHAR(120), customer_state CHAR(2),
    INDEX ix_customer_identity (customer_unique_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE sellers (
    seller_id CHAR(32) PRIMARY KEY, seller_zip_code_prefix VARCHAR(5),
    seller_city VARCHAR(120), seller_state CHAR(2)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE translations (
    product_category_name VARCHAR(120) PRIMARY KEY, product_category_name_english VARCHAR(120)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE products (
    product_id CHAR(32) PRIMARY KEY, product_category_name VARCHAR(120),
    product_name_lenght INT, product_description_lenght INT, product_photos_qty INT,
    product_weight_g INT, product_length_cm INT, product_height_cm INT, product_width_cm INT,
    INDEX ix_product_category (product_category_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE orders (
    order_id CHAR(32) PRIMARY KEY, customer_id CHAR(32) NOT NULL,
    order_status VARCHAR(20) NOT NULL, order_purchase_timestamp DATETIME NOT NULL,
    order_approved_at DATETIME, order_delivered_carrier_date DATETIME,
    order_delivered_customer_date DATETIME, order_estimated_delivery_date DATETIME NOT NULL,
    INDEX ix_order_purchase (order_purchase_timestamp),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE items (
    order_id CHAR(32) NOT NULL, order_item_id INT NOT NULL, product_id CHAR(32) NOT NULL,
    seller_id CHAR(32) NOT NULL, shipping_limit_date DATETIME,
    price DECIMAL(12,2), freight_value DECIMAL(12,2),
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE payments (
    order_id CHAR(32) NOT NULL, payment_sequential INT NOT NULL,
    payment_type VARCHAR(32), payment_installments INT, payment_value DECIMAL(12,2),
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE reviews (
    review_id CHAR(32) NOT NULL, order_id CHAR(32) NOT NULL,
    review_score INT NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title TEXT, review_comment_message TEXT,
    review_creation_date DATETIME, review_answer_timestamp DATETIME,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
