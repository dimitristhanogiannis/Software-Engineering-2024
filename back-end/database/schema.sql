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
  FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

-- Operator Table
CREATE TABLE soft_eng_tolls.`operator` (
  user_id INT NOT NULL,
  operator_id VARCHAR(4) NOT NULL,
  operator_name VARCHAR(255) NULL,
  operator_email VARCHAR(100) NOT NULL,
  PRIMARY KEY (user_id),
  FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
  CONSTRAINT operator_name_uniq UNIQUE (operator_name),
  CONSTRAINT operator_id_uniq UNIQUE (operator_id)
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
CREATE INDEX idx_toll_toll_operator_id ON `toll` (toll_operator_id);


-- Tag Table
CREATE TABLE soft_eng_tolls.`tag` (
  tag_ref VARCHAR(10) NOT NULL,
  balance DECIMAL(10, 2) NULL,
  tag_operator_id VARCHAR(4) NULL,
  PRIMARY KEY (tag_ref)
);
CREATE INDEX idx_tag_tag_operator_id ON `tag` (tag_operator_id);

-- Pass Table
CREATE TABLE soft_eng_tolls.`pass` (
    pass_id INT NOT NULL AUTO_INCREMENT,
    timestmp TIMESTAMP(6) NULL,
    toll_id VARCHAR(10) NULL,
    tag_ref VARCHAR(10) NULL,
    tag_operator_id VARCHAR(4) NULL,
    charge DECIMAL(10, 2) NULL,
    PRIMARY KEY (pass_id),
    FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref) ON DELETE CASCADE,
    FOREIGN KEY (toll_id) REFERENCES toll (toll_id) ON DELETE CASCADE
);

CREATE INDEX idx_pass_timestmp ON `pass` (timestmp);
CREATE INDEX idx_pass_toll_id ON `pass` (toll_id);
CREATE INDEX idx_pass_tag_ref ON `pass` (tag_ref);
CREATE INDEX idx_pass_tag_operator_id ON `pass` (tag_operator_id);

-- Operator Delinquency Table
CREATE TABLE soft_eng_tolls.`operator_delinquency` (
  debtor_id VARCHAR(4),
  creditor_id VARCHAR(4),
  debt DECIMAL(10, 2),
  day TIMESTAMP(6),
  PRIMARY KEY (debtor_id, creditor_id, day),
  FOREIGN KEY (debtor_id) REFERENCES operator(operator_id) 
    ON DELETE CASCADE,
  FOREIGN KEY (creditor_id) REFERENCES operator(operator_id)
    ON DELETE CASCADE
);


-- Tag-Operator Relationship
CREATE TABLE soft_eng_tolls.`tag_has_operator` (
  user_id INT NOT NULL,
  tag_ref VARCHAR(10) NOT NULL,
  PRIMARY KEY (user_id, tag_ref), 
  FOREIGN KEY (user_id) REFERENCES operator (user_id) ON DELETE CASCADE,
  FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref) ON DELETE CASCADE
);

-- Toll-Operator Relationship
CREATE TABLE soft_eng_tolls.`toll_belongsto_operator` (
  toll_id VARCHAR(10) NOT NULL,
  user_id INT NOT NULL,
  PRIMARY KEY (toll_id, user_id),
  FOREIGN KEY (toll_id) REFERENCES toll (toll_id) ON DELETE CASCADE ,
  FOREIGN KEY (user_id) REFERENCES operator (user_id) ON DELETE CASCADE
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



DELIMITER $$

CREATE TRIGGER insert_pass_creates_delinquency
AFTER INSERT ON pass
FOR EACH ROW
BEGIN
    DECLARE creditor_operator_id VARCHAR(4);
    DECLARE valid_debtor BOOLEAN;
    DECLARE valid_creditor BOOLEAN;

    -- Get the operator_id (creditor) who owns the toll
    SELECT toll_operator_id 
    INTO creditor_operator_id
    FROM toll 
    WHERE toll_id = NEW.toll_id;

    -- Verify both operators exist
    SELECT EXISTS(SELECT 1 FROM operator WHERE operator_id = NEW.tag_operator_id) INTO valid_debtor;
    SELECT EXISTS(SELECT 1 FROM operator WHERE operator_id = creditor_operator_id) INTO valid_creditor;

    -- If both operators exist and are different, create/update delinquency record
    IF valid_debtor AND valid_creditor AND NEW.tag_operator_id != creditor_operator_id THEN
        -- Check if there's an existing delinquency record for today
        IF EXISTS (
            SELECT 1 
            FROM operator_delinquency 
            WHERE debtor_id = NEW.tag_operator_id 
            AND creditor_id = creditor_operator_id
            AND DATE(day) = DATE(NEW.timestmp)
        ) THEN
            -- Update existing record
            UPDATE operator_delinquency 
            SET debt = debt + NEW.charge
            WHERE debtor_id = NEW.tag_operator_id 
            AND creditor_id = creditor_operator_id
            AND DATE(day) = DATE(NEW.timestmp);
        ELSE
            -- Create new record
            INSERT INTO operator_delinquency (
                debtor_id,
                creditor_id,
                debt,
                day
            ) VALUES (
                NEW.tag_operator_id,
                creditor_operator_id,
                NEW.charge,
                NEW.timestmp
            );
        END IF;
    END IF;
END$$

DELIMITER ;

-- Insert an admin user
INSERT INTO soft_eng_tolls.users (user_id, username, password)
VALUES (1, 'admin', 'freepasses4all');

INSERT INTO soft_eng_tolls.admin (user_id)
VALUES (1);