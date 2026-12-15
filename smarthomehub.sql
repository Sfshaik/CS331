-- SmartHomeHub schema
CREATE TABLE CUSTOMER (CID INT PRIMARY KEY, NAME VARCHAR(30), ADDRESS VARCHAR(50), EMAIL VARCHAR(30));
CREATE TABLE PLAN (PID INT PRIMARY KEY, PNAME VARCHAR(30), COST DECIMAL(10, 2));
CREATE TABLE HUB (
	HID INT PRIMARY KEY,
	LOCATION VARCHAR(50),
	DATE DATE,
	PID INT NOT NULL,
	CID INT NOT NULL,
	FOREIGN KEY (PID)
		REFERENCES PLAN(PID),
	FOREIGN KEY (CID)
		REFERENCES CUSTOMER(CID) ON DELETE CASCADE
);
CREATE TABLE DEVICE (
	DID INT PRIMARY KEY,
	STATUS VARCHAR(15),
	CATEGORY VARCHAR(30),
	DEVNAME VARCHAR(50), 
	HID INT NOT NULL,
	FOREIGN KEY (HID)
		REFERENCES HUB(HID) ON DELETE CASCADE
);
CREATE TABLE RULE (
	RID INT PRIMARY KEY,
	RNAME VARCHAR(30),
	HID INT NOT NULL,
	FOREIGN KEY (HID)
		REFERENCES HUB(HID) ON DELETE CASCADE
);
CREATE TABLE ACTION (
	AID INT PRIMARY KEY,
	ACTIONTYPE VARCHAR(30),
	DID INT NOT NULL,
	FOREIGN KEY (DID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE "TRIGGER" (
	TID INT PRIMARY KEY,
	CONDITION VARCHAR(100),
	DID INT NOT NULL,
	FOREIGN KEY (DID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE READING (
	READID INT PRIMARY KEY,
	READSTATUS VARCHAR(20),
	VALUE DECIMAL(10, 2),
	DID INT NOT NULL,
	FOREIGN KEY (DID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE EVENT (
EID INT PRIMARY KEY,
TIMESTAMP TIMESTAMP,
	DESCRIPTION VARCHAR(100),
	DID INT NOT NULL,
	FOREIGN KEY (DID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE S_CAMERA (
	SCID INT PRIMARY KEY,
	RESOLUTION VARCHAR(20),
	VIEWFIELD DECIMAL(5, 2),
	FOREIGN KEY (SCID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE S_LOCK (
	SLID INT PRIMARY KEY,
	LOCKTYPE VARCHAR(30),
	BATTERYLEVEL INT,
	FOREIGN KEY (SLID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE THERMOSTAT (
	THID INT PRIMARY KEY,
	MINTEMP INT,
	MAXTEMP INT,
	CHECK (MINTEMP < MAXTEMP),
	FOREIGN KEY (THID)
		REFERENCES DEVICE(DID) ON DELETE CASCADE
);
CREATE TABLE EXECUTES (
	AID INT,
	RID INT,
	PRIMARY KEY (AID, RID),
	FOREIGN KEY (AID)
		REFERENCES ACTION(AID) ON DELETE CASCADE,
	FOREIGN KEY (RID)
		REFERENCES RULE(RID) ON DELETE CASCADE
);
CREATE TABLE IS_ACTIVATED_BY (
	TID INT,
	RID INT,
	PRIMARY KEY (TID, RID),
	FOREIGN KEY (TID)
		REFERENCES "TRIGGER"(TID) ON DELETE CASCADE,
	FOREIGN KEY (RID)
		REFERENCES RULE(RID) ON DELETE CASCADE
);

INSERT INTO CUSTOMER (CID, NAME, ADDRESS, EMAIL)
VALUES
(1, 'Jane Doe', '123 Main St', 'jane@email.com'),
(2, 'John Doe', '345 Main St', 'john@email.com'),
(3, 'Alice Smith', '456 Elm St', 'alice@email.com'),
(4, 'Mark Smith', '679 Elm St', 'mark@email.com'),
(5, 'Harry Jones', '1000 Broadway Ln', 'harry@email.com');

INSERT INTO PLAN (PID, PNAME, COST)
VALUES
(1, 'Basic', 9.99),
(2, 'Premium', 19.99),
(3, 'Business', 99.99);

INSERT INTO HUB (HID, LOCATION, DATE, PID, CID)
VALUES
(1, 'Living Room', '2026-01-10', 1, 1),
(2, 'Main Bedroom', '2026-01-11', 1, 2),
(3, 'Meeting Room 1', '2026-01-01', 3, 5),
(4, 'Game Room', '2026-01-05', 2, 4),
(5, 'Trailer', '2026-01-11', 2, 3);

INSERT INTO DEVICE (DID, STATUS, CATEGORY, DEVNAME, HID)
VALUES
(1, 'Online', 'Smart Camera', 'Front Door Camera', 1),
(2, 'Online', 'Smart Lock', 'Front Door Lock', 1),
(3, 'Offline', 'Thermostat', 'Bedroom Thermostat', 2),
(4, 'Online', 'Smart Camera', 'Backyard Camera', 2),
(5, 'Online', 'Smart Lock', 'Back Door Lock', 1),
(6, 'Online', 'Thermostat', 'Living Room Thermostat', 1),
(7, 'Offline', 'Smart Camera', 'Garage Camera', 2),
(8, 'Online', 'Smart Lock', 'Bedroom Door Lock', 2),
(9, 'Online', 'Thermostat', 'Meeting Room Thermostat', 3),
(10, 'Online', 'Smart Camera', 'Meeting Room Camera', 3),
(11, 'Offline', 'Smart Lock', 'Game Room Door Lock', 4),
(12, 'Online', 'Thermostat', 'Game Room Thermostat', 4),
(13, 'Online', 'Smart Camera', 'Trailer Security Camera', 5),
(14, 'Offline', 'Thermostat', 'Trailer Thermostat', 5),
(15, 'Online', 'Smart Lock', 'Trailer Door Lock', 5);

INSERT INTO S_CAMERA (SCID, RESOLUTION, VIEWFIELD)
VALUES
(1, '1080p', 120.00),
(4, '4K', 160.00),
(7, '1080p', 180.00),
(10, '4K', 120.00),
(13, '1080p', 160.00);

INSERT INTO S_LOCK (SLID, LOCKTYPE, BATTERYLEVEL)
VALUES
(2, 'Deadbolt', 85),
(5, 'Knob', 100),
(8, 'Deadbolt', 30),
(11, 'Padlock', 75),
(15, 'Deadbolt', 60);

INSERT INTO THERMOSTAT (THID, MINTEMP, MAXTEMP)
VALUES
(3, 60, 80),
(6, 0, 100),
(9, 60, 100),
(12, 30, 80),
(14, 60, 80);

INSERT INTO RULE (RID, RNAME, HID)
VALUES
(1, 'Turn on security camera', 1),
(2, 'Adjust bedroom temperature', 2),
(3, 'Lock front door at night', 1),
(4, 'Turn on living room camera', 1),
(5, 'Lower bedroom temperature', 2),
(6, 'Activate garage security', 2),
(7, 'Monitor meeting room activity', 3),
(8, 'Adjust meeting room temperature', 3),
(9, 'Lock game room door', 4),
(10, 'Activate trailer security', 5);

INSERT INTO ACTION (AID, ACTIONTYPE, DID)
VALUES
(1, 'Start Recording', 1),
(2, 'Lock Door', 2),
(3, 'Adjust Temperature', 3),
(4, 'Start Recording', 4),
(5, 'Lock Door', 5),
(6, 'Adjust Temperature', 6),
(7, 'Start Recording', 7),
(8, 'Lock Door', 8),
(9, 'Adjust Temperature', 9),
(10, 'Start Recording', 10),
(11, 'Lock Door', 11),
(12, 'Adjust Temperature', 12);

INSERT INTO "TRIGGER" (TID, CONDITION, DID)
VALUES
(1, 'Motion detected', 1),
(2, 'Door closes', 2),
(3, 'Temperature below 65', 3),
(4, 'Motion detected in backyard', 4),
(5, 'Door unlocked', 5),
(6, 'Temperature above 75', 6),
(7, 'Motion detected in garage', 7),
(8, 'Door forced open', 8),
(9, 'Temperature below 68', 9),
(10, 'Motion detected in meeting room', 10);

INSERT INTO READING (READID, READSTATUS, VALUE, DID)
VALUES
(1, 'Normal', 72.50, 3),
(2, 'Normal', 68.00, 3),
(3, 'Low Battery', 15.00, 2),
(4, 'Normal', 70.00, 3),
(5, 'Normal', 45.00, 6),
(6, 'Normal', 68.50, 9),
(7, 'Normal', 72.00, 12),
(8, 'Normal', 65.00, 14),
(9, 'Normal', 98.00, 2),
(10, 'Normal', 85.00, 5),
(11, 'Low Battery', 20.00, 8),
(12, 'Normal', 92.00, 11),
(13, 'Normal', 78.00, 15),
(14, 'Normal', 1.00, 1),
(15, 'Normal', 1.00, 4),
(16, 'Normal', 0.00, 7),
(17, 'Normal', 1.00, 10),
(18, 'Normal', 0.00, 13),
(19, 'Normal', 73.50, 3),
(20, 'Normal', 71.00, 9);

INSERT INTO EVENT (EID, TIMESTAMP, DESCRIPTION, DID)
VALUES
(1, '2026-01-15 08:30:00', 'Motion detected', 1),
(2, '2026-01-15 09:00:00', 'Door locked', 2),
(3, '2026-02-02 10:15:00', 'Temperature changed', 3),
(4, '2026-02-02 11:00:00', 'Motion detected', 4),
(5, '2026-01-16 07:45:00', 'Motion detected at backyard', 4),
(6, '2026-01-17 08:15:00', 'Back door locked', 5),
(7, '2026-01-18 09:30:00', 'Temperature increased', 6),
(8, '2026-01-19 10:00:00', 'Motion detected in garage', 7),
(9, '2026-01-20 11:20:00', 'Bedroom door unlocked', 8),
(10, '2026-01-21 12:00:00', 'Temperature dropped', 9),
(11, '2026-01-22 13:15:00', 'Motion detected in meeting room', 10),
(12, '2026-01-23 14:30:00', 'Game room door locked', 11),
(13, '2026-01-24 15:45:00', 'Game room temperature changed', 12),
(14, '2026-01-25 16:00:00', 'Motion detected at trailer', 13),
(15, '2026-01-26 17:10:00', 'Trailer temperature changed', 14),
(16, '2026-01-27 18:20:00', 'Trailer door locked', 15),
(17, '2026-02-05 07:30:00', 'Motion detected at front door', 1),
(18, '2026-02-06 08:40:00', 'Front door unlocked', 2),
(19, '2026-02-07 09:50:00', 'Bedroom temperature increased', 3),
(20, '2026-02-10 10:15:00', 'Motion detected at backyard', 4),
(21, '2026-02-12 11:25:00', 'Back door unlocked', 5),
(22, '2026-02-15 12:35:00', 'Living room temperature decreased', 6),
(23, '2026-03-02 07:45:00', 'Motion detected in garage', 7),
(24, '2026-03-04 08:55:00', 'Bedroom door locked', 8),
(25, '2026-03-06 09:10:00', 'Meeting room temperature increased', 9),
(26, '2026-03-08 10:20:00', 'Motion detected in meeting room', 10),
(27, '2026-03-10 11:30:00', 'Game room door unlocked', 11),
(28, '2026-03-12 12:40:00', 'Trailer security camera detected motion', 13);

INSERT INTO EXECUTES (AID, RID)
VALUES
(1, 1),
(2, 1),
(3, 2),
(4, 4),
(5, 3),
(1, 6),
(2, 9),
(3, 5),
(4, 7),
(5, 10),
(1, 7),
(3, 8);

INSERT INTO IS_ACTIVATED_BY (TID, RID)
VALUES
(1, 1),
(2, 1),
(3, 2),
(4, 4),
(5, 3),
(6, 5),
(7, 6),
(8, 9),
(9, 8),
(10, 7);


-- LIVE DEMO QUERIES
INSERT INTO EVENT (EID, DID, TIMESTAMP, DESCRIPTION)
VALUES
(30, '2026-01-15 08:30:00', 'Motion detected', 1);


SELECT DISTINCT DID, DEVNAME
FROM DEVICE
WHERE HID = 1;