CREATE DATABASE  IF NOT EXISTS `finance` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `finance`;
-- MySQL dump 10.13  Distrib 8.0.42, for Linux (x86_64)
--
-- Host: localhost    Database: finance
-- ------------------------------------------------------
-- Server version	8.0.42-0ubuntu0.24.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `Budzet`
--

DROP TABLE IF EXISTS `Budzet`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Budzet` (
  `idBud` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) NOT NULL,
  `iznos` float NOT NULL,
  `tip` int NOT NULL,
  `datum` date NOT NULL,
  `idVal` int NOT NULL,
  `idKat` int DEFAULT NULL,
  `idRac` int DEFAULT NULL,
  `kIme` varchar(45) NOT NULL,
  `stanje` float NOT NULL,
  PRIMARY KEY (`idBud`),
  UNIQUE KEY `naziv` (`naziv`,`kIme`),
  KEY `FK_BudVal_idx` (`idVal`),
  KEY `FK_BudKat_idx` (`idKat`),
  KEY `FK_BudRac_idx` (`idRac`),
  KEY `FK_BudKor_idx` (`kIme`),
  KEY `FK_BudTip` (`tip`),
  CONSTRAINT `FK_BudKat` FOREIGN KEY (`idKat`) REFERENCES `Kategorija` (`idKat`),
  CONSTRAINT `FK_BudKor` FOREIGN KEY (`kIme`) REFERENCES `Reg_korisnik` (`kIme`),
  CONSTRAINT `FK_BudRac` FOREIGN KEY (`idRac`) REFERENCES `Racun` (`idRac`),
  CONSTRAINT `FK_BudTip` FOREIGN KEY (`tip`) REFERENCES `Tip_budzet` (`idtip_budzet`),
  CONSTRAINT `FK_BudVal` FOREIGN KEY (`idVal`) REFERENCES `Valuta` (`idVal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Budzet`
--

LOCK TABLES `Budzet` WRITE;
/*!40000 ALTER TABLE `Budzet` DISABLE KEYS */;
/*!40000 ALTER TABLE `Budzet` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Dugovanje`
--

DROP TABLE IF EXISTS `Dugovanje`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Dugovanje` (
  `idDug` int NOT NULL AUTO_INCREMENT,
  `idPre` int NOT NULL,
  `rBr` int NOT NULL,
  `datum` date NOT NULL,
  `cena` float NOT NULL,
  `idTra` int DEFAULT NULL,
  `poruka` varchar(255) DEFAULT NULL,
  PRIMARY KEY(`idDug`),
  UNIQUE KEY `Dugovanje_UNIQUE` (`idPre`,`rBr`),
  KEY `FK_DugPret_idx` (`idPre`),
  KEY `fk_Dugovanje_Transakcija1_idx` (`idTra`),
  CONSTRAINT `fk_Dugovanje_Transakcija1` FOREIGN KEY (`idTra`) REFERENCES `Transakcija` (`idTra`),
  CONSTRAINT `FK_DugPret` FOREIGN KEY (`idPre`) REFERENCES `Pretplata` (`idPre`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Dugovanje`
--

LOCK TABLES `Dugovanje` WRITE;
/*!40000 ALTER TABLE `Dugovanje` DISABLE KEYS */;
/*!40000 ALTER TABLE `Dugovanje` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Kategorija`
--

DROP TABLE IF EXISTS `Kategorija`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Kategorija` (
  `idKat` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) NOT NULL,
  PRIMARY KEY (`idKat`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Kategorija`
--

LOCK TABLES `Kategorija` WRITE;
/*!40000 ALTER TABLE `Kategorija` DISABLE KEYS */;
/*!40000 ALTER TABLE `Kategorija` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Korisnik`
--

DROP TABLE IF EXISTS `Korisnik`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Korisnik` (
  `kIme` varchar(45) NOT NULL,
  `lozinka` varchar(45) NOT NULL,
  `email` varchar(45) NOT NULL,
  PRIMARY KEY (`kIme`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Korisnik`
--

LOCK TABLES `Korisnik` WRITE;
/*!40000 ALTER TABLE `Korisnik` DISABLE KEYS */;
/*!40000 ALTER TABLE `Korisnik` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Kurs`
--

DROP TABLE IF EXISTS `Kurs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Kurs` (
  `idKurs` int NOT NULL AUTO_INCREMENT,
  `idVal` int NOT NULL,
  `datum` date NOT NULL,
  `kurs` float NOT NULL,
  PRIMARY KEY(`idKurs`),
  UNIQUE KEY `kurs_UNIQUE` (`idVal`,`datum`),
  KEY `FK_KursVal_idx` (`idVal`),
  CONSTRAINT `FK_KursVal` FOREIGN KEY (`idVal`) REFERENCES `Valuta` (`idVal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Kurs`
--

LOCK TABLES `Kurs` WRITE;
/*!40000 ALTER TABLE `Kurs` DISABLE KEYS */;
/*!40000 ALTER TABLE `Kurs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Pretplata`
--

DROP TABLE IF EXISTS `Pretplata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Pretplata` (
  `idPre` int NOT NULL AUTO_INCREMENT,
  `kIme` varchar(45) NOT NULL,
  `idUsl` int NOT NULL,
  `datum` date NOT NULL,
  `cena` float NOT NULL,
  PRIMARY KEY(`idPre`),
  KEY `FK_PretUsl_idx` (`idUsl`),
  CONSTRAINT `FK_PretKor` FOREIGN KEY (`kIme`) REFERENCES `Reg_korisnik` (`kIme`),
  CONSTRAINT `FK_PretUsl` FOREIGN KEY (`idUsl`) REFERENCES `Usluga` (`idUsl`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Pretplata`
--

LOCK TABLES `Pretplata` WRITE;
/*!40000 ALTER TABLE `Pretplata` DISABLE KEYS */;
/*!40000 ALTER TABLE `Pretplata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Pruzalac_usluga`
--

DROP TABLE IF EXISTS `Pruzalac_usluga`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Pruzalac_usluga` (
  `kIme` varchar(45) NOT NULL,
  `naziv` varchar(45) NOT NULL,
  PRIMARY KEY (`kIme`),
  UNIQUE KEY `naziv_UNIQUE` (`naziv`),
  CONSTRAINT `FK_PruzalacKorisnik` FOREIGN KEY (`kIme`) REFERENCES `Korisnik` (`kIme`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Pruzalac_usluga`
--

LOCK TABLES `Pruzalac_usluga` WRITE;
/*!40000 ALTER TABLE `Pruzalac_usluga` DISABLE KEYS */;
/*!40000 ALTER TABLE `Pruzalac_usluga` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Racun`
--

DROP TABLE IF EXISTS `Racun`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Racun` (
  `idRac` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) NOT NULL,
  `tip` int NOT NULL,
  `Stanje` float NOT NULL,
  `idVal` int NOT NULL,
  `kIme` varchar(45) NOT NULL,
  PRIMARY KEY (`idRac`),
  UNIQUE KEY `kIme` (`kIme`,`naziv`),
  KEY `FK_RacunValuta_idx` (`idVal`),
  KEY `FK_RacunKorisnik_idx` (`kIme`),
  KEY `FK_RacunTip_idx` (`tip`),
  CONSTRAINT `FK_RacunKorisnik` FOREIGN KEY (`kIme`) REFERENCES `Reg_korisnik` (`kIme`),
  CONSTRAINT `FK_RacunTip` FOREIGN KEY (`tip`) REFERENCES `Tip_racun` (`idtip_racun`),
  CONSTRAINT `FK_RacunValuta` FOREIGN KEY (`idVal`) REFERENCES `Valuta` (`idVal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Racun`
--

LOCK TABLES `Racun` WRITE;
/*!40000 ALTER TABLE `Racun` DISABLE KEYS */;
/*!40000 ALTER TABLE `Racun` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Reg_korisnik`
--

DROP TABLE IF EXISTS `Reg_korisnik`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Reg_korisnik` (
  `kIme` varchar(45) NOT NULL,
  PRIMARY KEY (`kIme`),
  CONSTRAINT `FK_RegKor_Kor` FOREIGN KEY (`kIme`) REFERENCES `Korisnik` (`kIme`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Reg_korisnik`
--

LOCK TABLES `Reg_korisnik` WRITE;
/*!40000 ALTER TABLE `Reg_korisnik` DISABLE KEYS */;
/*!40000 ALTER TABLE `Reg_korisnik` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Tip_budzet`
--

DROP TABLE IF EXISTS `Tip_budzet`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Tip_budzet` (
  `idtip_budzet` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`idtip_budzet`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Tip_budzet`
--

LOCK TABLES `Tip_budzet` WRITE;
/*!40000 ALTER TABLE `Tip_budzet` DISABLE KEYS */;
INSERT INTO `Tip_budzet` VALUES (1,'Štednja'),(2,'Potrošnja');
/*!40000 ALTER TABLE `Tip_budzet` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Tip_racun`
--

DROP TABLE IF EXISTS `Tip_racun`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Tip_racun` (
  `idtip_racun` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`idtip_racun`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Tip_racun`
--

LOCK TABLES `Tip_racun` WRITE;
/*!40000 ALTER TABLE `Tip_racun` DISABLE KEYS */;
INSERT INTO `Tip_racun` VALUES (1,'Keš'),(2,'Tekući račun'),(3,'Žiro račun'),(4,'Štedni račun');
/*!40000 ALTER TABLE `Tip_racun` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Tip_transakcija`
--

DROP TABLE IF EXISTS `Tip_transakcija`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Tip_transakcija` (
  `idtip_transakcija` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`idtip_transakcija`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Tip_transakcija`
--

LOCK TABLES `Tip_transakcija` WRITE;
/*!40000 ALTER TABLE `Tip_transakcija` DISABLE KEYS */;
INSERT INTO `Tip_transakcija` VALUES (1,'Prihod'),(2,'Rashod'),(3,'Transfer');
/*!40000 ALTER TABLE `Tip_transakcija` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Transakcija`
--

DROP TABLE IF EXISTS `Transakcija`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Transakcija` (
  `idTra` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) NOT NULL,
  `iznos` float NOT NULL,
  `datum` date NOT NULL,
  `tip` int NOT NULL,
  `racSa` int DEFAULT NULL,
  `racNa` int DEFAULT NULL,
  `idKat` int NOT NULL,
  `idVal` int NOT NULL,
  PRIMARY KEY (`idTra`),
  KEY `FK_TranRacSa_idx` (`racSa`),
  KEY `FK_TranRacNa_idx` (`racNa`),
  KEY `FK_TranKat_idx` (`idKat`),
  KEY `FK_TranVal_idx` (`idVal`),
  KEY `FK_TranTip` (`tip`),
  CONSTRAINT `FK_TranKat` FOREIGN KEY (`idKat`) REFERENCES `Kategorija` (`idKat`),
  CONSTRAINT `FK_TranRacNa` FOREIGN KEY (`racNa`) REFERENCES `Racun` (`idRac`),
  CONSTRAINT `FK_TranRacSa` FOREIGN KEY (`racSa`) REFERENCES `Racun` (`idRac`),
  CONSTRAINT `FK_TranTip` FOREIGN KEY (`tip`) REFERENCES `Tip_transakcija` (`idtip_transakcija`),
  CONSTRAINT `FK_TranVal` FOREIGN KEY (`idVal`) REFERENCES `Valuta` (`idVal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Transakcija`
--

LOCK TABLES `Transakcija` WRITE;
/*!40000 ALTER TABLE `Transakcija` DISABLE KEYS */;
/*!40000 ALTER TABLE `Transakcija` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Usluga`
--

DROP TABLE IF EXISTS `Usluga`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Usluga` (
  `idUsl` int NOT NULL AUTO_INCREMENT,
  `naziv` varchar(45) NOT NULL,
  `cena` float NOT NULL,
  `period` varchar(45) NOT NULL,
  `puta` int NOT NULL,
  `kIme` varchar(45) NOT NULL,
  PRIMARY KEY (`idUsl`),
  UNIQUE KEY `naziv` (`naziv`,`kIme`),
  KEY `FK_UslPruz_idx` (`kIme`),
  CONSTRAINT `FK_UslPruz` FOREIGN KEY (`kIme`) REFERENCES `Korisnik` (`kIme`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Usluga`
--

LOCK TABLES `Usluga` WRITE;
/*!40000 ALTER TABLE `Usluga` DISABLE KEYS */;
/*!40000 ALTER TABLE `Usluga` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Valuta`
--

DROP TABLE IF EXISTS `Valuta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Valuta` (
  `idVal` int NOT NULL AUTO_INCREMENT,
  `naziv` char(3) NOT NULL,
  PRIMARY KEY (`idVal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Valuta`
--

LOCK TABLES `Valuta` WRITE;
/*!40000 ALTER TABLE `Valuta` DISABLE KEYS */;
INSERT INTO `Valuta` VALUES (1,'RSD'),(2,'EUR'),(3,'USD'),(4,'CHF'),(5,'GBP'),(6,'AUD'),(7,'CAD'),(8,'SEK'),(9,'DKK'),(10,'NOK'),(11,'JPY'),(12,'RUB'),(13,'CNY'),(14,'KWD'),(15,'PLN'),(16,'CZK'),(17,'HUF'),(18,'BAM');
/*!40000 ALTER TABLE `Valuta` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-09-08 21:20:05
