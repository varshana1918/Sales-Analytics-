-- MySQL dump 10.13  Distrib 8.0.44, for Win64 (x86_64)
--
-- Host: localhost    Database: electronics_sales
-- ------------------------------------------------------
-- Server version	8.0.44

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
-- Table structure for table `suppliers`
--

DROP TABLE IF EXISTS `suppliers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `suppliers` (
  `supplier_id` int NOT NULL AUTO_INCREMENT,
  `supplier_name` varchar(150) NOT NULL,
  `contact_person` varchar(100) DEFAULT NULL,
  `email` varchar(150) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `products_supplied` int DEFAULT '0',
  `status` varchar(30) DEFAULT 'Active',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`supplier_id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `suppliers`
--

LOCK TABLES `suppliers` WRITE;
/*!40000 ALTER TABLE `suppliers` DISABLE KEYS */;
INSERT INTO `suppliers` VALUES (1,'ABC Electronics','Ramesh Kumar','abc@example.com','9876543210','Chennai',25,'Active','2026-10-24 16:46:59'),(2,'Sri Tech Suppliers','Suresh Kumar','sri@example.com','9876543211','Coimbatore',18,'Active','2026-10-24 16:46:59'),(3,'Global Components','Arun Kumar','arun@example.com','9876543212','Bengaluru',30,'Active','2026-10-24 16:46:59'),(4,'Digital World','Karthik Raj','digital@example.com','9876543213','Madurai',12,'Active','2026-10-24 16:46:59'),(5,'Smart Devices Supply','Vijay Kumar','smart@example.com','9876543214','Trichy',20,'Active','2026-10-24 16:46:59'),(6,'ABC Electronics','Ramesh Kumar','abc@example.com','9876543210','Chennai',25,'Active','2026-10-24 16:47:36'),(7,'Sri Tech Suppliers','Suresh Kumar','sri@example.com','9876543211','Coimbatore',18,'Active','2026-10-24 16:47:36'),(8,'Global Components','Arun Kumar','arun@example.com','9876543212','Bengaluru',30,'Active','2026-10-24 16:47:36'),(9,'Digital World','Karthik Raj','digital@example.com','9876543213','Madurai',12,'Active','2026-10-24 16:47:36'),(10,'Smart Devices Supply','Vijay Kumar','smart@example.com','9876543214','Trichy',20,'Active','2026-10-24 16:47:36'),(11,'ABC Electronics','Ramesh Kumar','abc@example.com','9876543210','Chennai',25,'Active','2026-10-24 16:49:55'),(12,'Sri Tech Suppliers','Suresh Kumar','sri@example.com','9876543211','Coimbatore',18,'Active','2026-10-24 16:49:55'),(13,'Global Components','Arun Kumar','arun@example.com','9876543212','Bengaluru',30,'Active','2026-10-24 16:49:55'),(14,'Digital World','Karthik Raj','digital@example.com','9876543213','Madurai',12,'Active','2026-10-24 16:49:55'),(15,'Smart Devices Supply','Vijay Kumar','smart@example.com','9876543214','Trichy',20,'Active','2026-10-24 16:49:55');
/*!40000 ALTER TABLE `suppliers` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-02 21:44:31
