DROP SCHEMA IF EXISTS soft_eng_tolls;
CREATE SCHEMA soft_eng_tolls;

-- Users Table
CREATE TABLE soft_eng_tolls.`users` (
  user_id INT(10) NOT NULL,
  username VARCHAR(255) NOT NULL,    
  pass VARCHAR(255) NOT NULL,
  PRIMARY KEY (user_id),
  CONSTRAINT user_username_uniq UNIQUE (username)
);

-- Admin Table
CREATE TABLE soft_eng_tolls.`admin` (
  user_id INT(10) NOT NULL,
  username VARCHAR(255) NOT NULL,    
  pass VARCHAR(255) NOT NULL,
  PRIMARY KEY (user_id),
  FOREIGN KEY (user_id) REFERENCES users (user_id),
  CONSTRAINT admin_username_uniq UNIQUE (username)
);

-- Operator Table
CREATE TABLE soft_eng_tolls.`operator` (
  user_id INT(10) NOT NULL,
  operator_id VARCHAR(4) NOT NULL,
  username VARCHAR(255) NOT NULL,    
  pass VARCHAR(255) NOT NULL,
  operator_name VARCHAR(255) NULL,
  operator_email VARCHAR(100) NOT NULL,
  PRIMARY KEY (user_id),
  FOREIGN KEY (user_id) REFERENCES users (user_id),
  CONSTRAINT operator_username_uniq UNIQUE (username),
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
  pass_id INT(10) NOT NULL AUTO_INCREMENT,
  timestmp TIMESTAMP(6) NULL,
  toll_id VARCHAR(10) NULL,
  tag_ref VARCHAR(10) NULL,
  tag_operator_id VARCHAR(4) NULL,
  charge DECIMAL(10, 2) NULL,
  PRIMARY KEY (pass_id),
  FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref),
  FOREIGN KEY (toll_id) REFERENCES toll (toll_id)
);

-- Operator Delinquency Table
CREATE TABLE soft_eng_tolls.`operator_deliquency` (
  debtor_user_id INT(10),
  creditor_user_id INT(10),
  debt DECIMAL(10, 2),
  day TIMESTAMP(6),
  FOREIGN KEY (debtor_user_id) REFERENCES operator (user_id),
  FOREIGN KEY (creditor_user_id) REFERENCES operator (user_id)
);

-- Tag-Operator Relationship
CREATE TABLE soft_eng_tolls.`tag_has_operator` (
  user_id INT(10) NOT NULL,
  tag_ref VARCHAR(10) NOT NULL,
  PRIMARY KEY (user_id, tag_ref), 
  FOREIGN KEY (user_id) REFERENCES operator (user_id),
  FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref)
);

-- Pass-Tag Relationship
CREATE TABLE soft_eng_tolls.`pass_uses_tag` (
  tag_ref VARCHAR(10) NOT NULL,
  pass_id INT(10) NOT NULL,
  PRIMARY KEY (tag_ref, pass_id),
  FOREIGN KEY (pass_id) REFERENCES pass (pass_id),
  FOREIGN KEY (tag_ref) REFERENCES tag (tag_ref)
);

-- Toll-Operator Relationship
CREATE TABLE soft_eng_tolls.`toll_belongsto_operator` (
  toll_id VARCHAR(10) NOT NULL,
  user_id INT(10) NOT NULL,
  PRIMARY KEY (toll_id, user_id),
  FOREIGN KEY (toll_id) REFERENCES toll (toll_id),
  FOREIGN KEY (user_id) REFERENCES operator (user_id)
);