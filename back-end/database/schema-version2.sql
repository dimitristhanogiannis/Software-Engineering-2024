DROP SCHEMA IF EXISTS soft_eng_tolls;
CREATE SCHEMA soft_eng_tolls;
USE soft_eng_tolls;

-- Users Table
CREATE TABLE soft_eng_tolls.`users` (
  user_id INT NOT NULL,
  username VARCHAR(255) NOT NULL,    
  password VARCHAR(255) NOT NULL,
  PRIMARY KEY (user_id),
  CONSTRAINT user_username_uniq UNIQUE (username)
);

-- Admin Table
CREATE TABLE soft_eng_tolls.`admin` (
  user_id INT NOT NULL,
  PRIMARY KEY (user_id),
  FOREIGN KEY (user_id) REFERENCES users (user_id)
);

-- Operator Table
CREATE TABLE soft_eng_tolls.`operator` (
  user_id INT NOT NULL,
  operator_id VARCHAR(4) NOT NULL,
  operator_name VARCHAR(255) NULL,
  operator_email VARCHAR(100) NOT NULL,
  PRIMARY KEY (user_id),
  FOREIGN KEY (user_id) REFERENCES users (user_id),
  CONSTRAINT operator_name_uniq UNIQUE (operator_name)
);

-- Toll Table
CREATE TABLE soft_eng_tolls.`toll` (
  toll_operator_id VARCHAR(4),
  operator_name VARCHAR(255),
  toll_id VARCHAR(10) NOT NULL,
  toll_name VARCHAR(255) NULL,
  PM VARCHAR(4) NULL,
  locality VARCHAR(255) NULL,
  road VARCHAR(255) NULL,
  lat DOUBLE NULL,
  longitude DOUBLE NULL,
  toll_email VARCHAR(255) NOT NULL,
  Price1 DECIMAL(10, 2) NOT NULL,
  Price2 DECIMAL(10, 2) NOT NULL,
  Price3 DECIMAL(10, 2) NOT NULL,
  Price4 DECIMAL(10, 2) NOT NULL,
  
  PRIMARY KEY (toll_id),
  CONSTRAINT toll_name_uniq UNIQUE (toll_name)
);

-- Tag Table
CREATE TABLE soft_eng_tolls.`tag` (
  tag_ref VARCHAR(10) NOT NULL,
  balance DECIMAL(10, 2) NULL,
  tag_operator_id VARCHAR(4) NULL,
  PRIMARY KEY (tag_ref)
);

-- Pass Table
CREATE TABLE soft_eng_tolls.`pass` (
    pass_id INT NOT NULL AUTO_INCREMENT,
    timestmp TIMESTAMP(6) NULL,
    toll_id VARCHAR(10) NULL,
    tag_ref VARCHAR(10) NULL,
    tag_operator_id VARCHAR(4) NULL,
    charge DECIMAL(10, 2) NULL,
    PRIMARY KEY (pass_id),
    FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref),
    FOREIGN KEY (toll_id) REFERENCES toll (toll_id) ON DELETE CASCADE  -- Modified line
);

-- Operator Delinquency Table
CREATE TABLE soft_eng_tolls.`operator_deliquency` (
  debtor_user_id INT,
  creditor_user_id INT,
  debt DECIMAL(10, 2),
  day TIMESTAMP(6),
  FOREIGN KEY (debtor_user_id) REFERENCES operator (user_id),
  FOREIGN KEY (creditor_user_id) REFERENCES operator (user_id)
);

-- Tag-Operator Relationship
CREATE TABLE soft_eng_tolls.`tag_has_operator` (
  user_id INT NOT NULL,
  tag_ref VARCHAR(10) NOT NULL,
  PRIMARY KEY (user_id, tag_ref), 
  FOREIGN KEY (user_id) REFERENCES operator (user_id),
  FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref)
);

-- Toll-Operator Relationship
CREATE TABLE soft_eng_tolls.`toll_belongsto_operator` (
  toll_id VARCHAR(10) NOT NULL,
  user_id INT NOT NULL,
  PRIMARY KEY (toll_id, user_id),
  FOREIGN KEY (toll_id) REFERENCES toll (toll_id) ON DELETE CASCADE ,
  FOREIGN KEY (user_id) REFERENCES operator (user_id)
);

-- Trigger for updating tables on pass insertion
DELIMITER $$

CREATE TRIGGER insert_pass_creates_tag_and_operator
AFTER INSERT ON pass
FOR EACH ROW
BEGIN
    -- Insert into the 'tag' table if it doesn't already exist
    IF NOT EXISTS (
        SELECT 1 FROM tag WHERE tag_ref = NEW.tag_ref
    ) THEN
        INSERT INTO tag (tag_ref, balance, tag_operator_id)
        VALUES (NEW.tag_ref, 0.00, NEW.tag_operator_id);
    END IF;

    -- Insert into 'tag_has_operator' to establish the relationship
    IF NOT EXISTS (
        SELECT 1 FROM tag_has_operator 
        WHERE user_id = (SELECT user_id FROM operator WHERE operator_id = NEW.tag_operator_id)
          AND tag_ref = NEW.tag_ref
    ) THEN
        INSERT INTO tag_has_operator (user_id, tag_ref)
        VALUES (
            (SELECT user_id FROM operator WHERE operator_id = NEW.tag_operator_id),
            NEW.tag_ref
        );
    END IF;
END$$

DELIMITER ;

-- Trigger for updating users and relationships on toll insertion
DELIMITER $$

CREATE TRIGGER insert_toll_creates_user_operator_and_relationship
AFTER INSERT ON toll
FOR EACH ROW
BEGIN
    DECLARE new_user_id INT;

    -- Check if the user exists in the 'users' table
    SELECT user_id INTO new_user_id
    FROM users
    WHERE username = NEW.operator_name;

    -- If user doesn't exist, insert a new user with a unique 'user_id'
    IF new_user_id IS NULL THEN
        -- Find the next available user_id manually
        SELECT IFNULL(MAX(user_id), 0) + 1 INTO new_user_id FROM users;

        -- Insert the new user
        INSERT INTO users (user_id, username, password)
        VALUES (new_user_id, NEW.operator_name, 'default_password');  -- Use a placeholder password
    END IF;

    -- Insert into 'operator' table if the operator does not already exist
    IF NOT EXISTS (
        SELECT 1 FROM operator WHERE operator_id = NEW.toll_operator_id
    ) THEN
        INSERT INTO operator (user_id, operator_id, operator_name, operator_email)
        VALUES (
            new_user_id,
            NEW.toll_operator_id,
            NEW.operator_name,
            CONCAT(NEW.operator_name, '@defaultemail.com') -- Placeholder email
        );
    END IF;

    -- Insert into 'toll_belongsto_operator' table to establish the relationship
    IF NOT EXISTS (
        SELECT 1 FROM toll_belongsto_operator 
        WHERE toll_id = NEW.toll_id
          AND user_id = new_user_id
    ) THEN
        INSERT INTO toll_belongsto_operator (toll_id, user_id)
        VALUES (
            NEW.toll_id,
            new_user_id
        );
    END IF;
END$$

DELIMITER ;

<<<<<<< HEAD
-- Insert an admin user
INSERT INTO soft_eng_tolls.users (user_id, username, password)
VALUES (1, 'adminuser', 'adminpassword');
=======

-- Εισαγωγη ενός admin χρήστη
INSERT INTO soft_eng_tolls.users (user_id, username, password)
VALUES (9, 'adminuser', 'adminpassword');
>>>>>>> 3a46a2475e25c7a7cf04d6a537d504047698195c

INSERT INTO soft_eng_tolls.admin (user_id)
VALUES (1);
