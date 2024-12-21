CREATE SCHEMA `Soft-eng-tolls` ;

CREATE TABLE `soft-eng-tolls`.`user` (
 `user_id` INT(10) NOT NULL,
 `username` VARCHAR(255),	
 `password` VARCHAR(255),
 PRIMARY KEY (`user_id`),
 CONSTRAINT constr UNIQUE (`username`));

CREATE TABLE `soft-eng-tolls`.`admin` (
 `user_id` INT(10) NOT NULL,
 `username` VARCHAR(255),	
 `password` VARCHAR(255),
  PRIMARY KEY (`user_id`),
  FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`),
 CONSTRAINT constr UNIQUE (`username`));

CREATE TABLE `soft-eng-tolls`.`operator` (
  `user_id` INT(10) NOT NULL,
  `username` VARCHAR(255),	
  `password` VARCHAR(255),
  `operator_name` VARCHAR(255) NULL,
  `operator_email` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`user_id`),
  FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`),
  CONSTRAINT constr UNIQUE (`username`),
  CONSTRAINT constr2 UNIQUE (`operator_name`)
);

CREATE TABLE `Soft-eng-tolls`.`Toll` (
  `toll_id` VARCHAR(10) NOT NULL,
  `toll_name` VARCHAR(255) NULL,
  `locality` VARCHAR(255) NULL,
  `road` VARCHAR(255) NULL,
  `lat` REAL NULL,
  `long` REAL NULL,
  `toll_email` VARCHAR(255) NOT NULL,
  `Price1` REAL NOT NULL,
  `Price2` REAL NOT NULL,
  `Price3` REAL NOT NULL,
  `Price4` REAL NOT NULL,
  `PM` VARCHAR(4) NULL,
  `toll_operator_id` INT(10),
  PRIMARY KEY (`toll_id`),
  FOREIGN KEY (`toll_operator_id`) REFERENCES `operator` (`user_id`),
  CONSTRAINT constr UNIQUE (toll_name)
  );
  
CREATE TABLE `soft-eng-tolls`.`tag` (
  `tag_ref` VARCHAR(10) NOT NULL,
  `balance` REAL NULL,
  `tag_operator_id` INT(10) NULL,
  PRIMARY KEY (`tag_ref`),
  FOREIGN KEY (`tag_operator_id`) REFERENCES `operator` (`user_id`)
  );
  
  
  CREATE TABLE `soft-eng-tolls`.`Pass` (
  `pass_id` INT(10) NOT NULL,
  `timestamp` TIMESTAMP(6) NULL,
  `charge` REAL NULL,
  `tag_ref` VARCHAR(10) NULL,
  `tag_operator_id` INT(10) NULL,
  `toll_id` VARCHAR(10) NULL,
  `toll_operator_id` INT(10) NULL,
  PRIMARY KEY (`pass_id`),
  FOREIGN KEY (`tag_ref`) REFERENCES `tag` (`tag_ref`),
  FOREIGN KEY (`tag_operator_id`) REFERENCES `operator` (`user_id`),
  FOREIGN KEY (`toll_id`) REFERENCES `toll` (`toll_id`),
  FOREIGN KEY (`toll_operator_id`) REFERENCES `operator` (`user_id`));

  CREATE TABLE `soft-eng-tolls`.`operator_deliquency`(
  `debtor_operator_id` INT(10),
  `creditor_operator_id`  INT(10),
  `debt` REAL,
  `day` TIMESTAMP(6),
  FOREIGN KEY (`debtor_operator_id`) REFERENCES `operator` (`user_id`),
  FOREIGN KEY (`creditor_operator_id`) REFERENCES `operator` (`user_id`));
  

CREATE TABLE `soft-eng-tolls`.`tag_has_operator`(
`operator_id` INT(10), NOT NULL
`tag_ref` VARCHAR(10) NOT NULL,
 PRIMARY KEY (`operator_id`, `tag_ref`), 
 FOREIGN KEY (`operator_id`) REFERENCES `operator` (`user_id`),
 FOREIGN KEY (`tag_ref`) REFERENCES `tag` (`tag_ref`)
);

CREATE TABLE `soft-eng-tolls`.`pass_uses_tag`(
`tag_ref` VARCHAR(10) NOT NULL,
`pass_id` INT(10) NOT NULL,
PRIMARY KEY (`tag_ref`, `pass_id`),
FOREIGN KEY (`pass_id`) REFERENCES `pass` (`pass_id`),
FOREIGN KEY (`tag_ref`) REFERENCES `tag` (`tag_ref`)
);

CREATE TABLE `soft-eng-tolls`.`toll_belongsto_operator`(
`toll_id` VARCHAR(10) NOT NULL,
`operator_id` INT(10) NOT NULL,
PRIMARY KEY (`toll_id`, `operator_id`),
FOREIGN KEY (`toll_id`) REFERENCES `toll` (`toll_id`),
FOREIGN KEY (`operator_id`) REFERENCES `operator` (`user_id`)
);

  