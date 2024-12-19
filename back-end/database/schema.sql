/*(Εδω θα βαλουμε τον κωδικα sql για την βάση)
Θα πρεπει να βρούμε τρόπο αυτη η βάση να μπορεί να γίνει populate με τα csv αρχεια.*/

CREATE DATABASE testDB;

USE testdb;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL
);

INSERT INTO users (username, email) 
VALUES 
  ('user1', 'user1@example.com'),
  ('user2', 'user2@example.com'),
  ('user3', 'user3@example.com');


/* Για απομακρυσμενη συνδεση 
CREATE USER 'root'@'%' IDENTIFIED BY 'dimitris1234';
GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;
FLUSH PRIVILEGES;
*/