-- phpMyAdmin SQL Dump
-- version 3.3.9
-- http://www.phpmyadmin.net
--
-- Host: localhost
-- Generation Time: Mar 12, 2026 at 06:41 AM
-- Server version: 5.5.8
-- PHP Version: 5.3.5

SET SQL_MODE="NO_AUTO_VALUE_ON_ZERO";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;

--
-- Database: `databreach`
--

-- --------------------------------------------------------

--
-- Table structure for table `downloads`
--

CREATE TABLE IF NOT EXISTS `downloads` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `ownerid` int(11) NOT NULL,
  `uid` int(11) NOT NULL,
  `uname` varchar(50) NOT NULL,
  `filename` varchar(50) NOT NULL,
  `date` date NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=5 ;

--
-- Dumping data for table `downloads`
--

INSERT INTO `downloads` (`id`, `ownerid`, `uid`, `uname`, `filename`, `date`) VALUES
(3, 4, 4, 'Devadharshini', '2208.pdf', '2026-01-12'),
(4, 6, 6, 'deva ', 'Screenshot', '2026-03-11');

-- --------------------------------------------------------

--
-- Table structure for table `files`
--

CREATE TABLE IF NOT EXISTS `files` (
  `fid` int(11) NOT NULL AUTO_INCREMENT,
  `uid` int(11) NOT NULL,
  `filename` varchar(10) NOT NULL,
  `filepath` varchar(255) NOT NULL,
  `skey` varchar(5) NOT NULL,
  PRIMARY KEY (`fid`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=13 ;

--
-- Dumping data for table `files`
--

INSERT INTO `files` (`fid`, `uid`, `filename`, `filepath`, `skey`) VALUES
(9, 4, '2208.pdf', 'static/uploads\\2208.pdf', '201'),
(10, 5, '2217-2743-', 'static/uploads\\2217-2743-1-SM.pdf', '123'),
(11, 5, 'doctor.jpg', 'static/uploads\\doctor.jpg', '12345'),
(12, 6, 'Screenshot', 'static/uploads\\Screenshot (2).png', '123');

-- --------------------------------------------------------

--
-- Table structure for table `intrusion`
--

CREATE TABLE IF NOT EXISTS `intrusion` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `ownerid` int(11) NOT NULL,
  `uid` int(11) NOT NULL,
  `uname` varchar(50) NOT NULL,
  `ipaddress` varchar(255) NOT NULL,
  `filename` varchar(100) NOT NULL,
  `date` date NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=5 ;

--
-- Dumping data for table `intrusion`
--

INSERT INTO `intrusion` (`id`, `ownerid`, `uid`, `uname`, `ipaddress`, `filename`, `date`) VALUES
(2, 5, 4, 'Devadharshini', '192.168.1.4', '2217-2743-', '2026-01-12'),
(3, 5, 4, 'Devadharshini', '192.168.1.5', 'doctor.jpg', '2026-01-19'),
(4, 6, 7, 'kani', '192.168.1.5', 'Screenshot', '2026-03-11');

-- --------------------------------------------------------

--
-- Table structure for table `malware_links`
--

CREATE TABLE IF NOT EXISTS `malware_links` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `sender_id` int(11) NOT NULL,
  `receiver_id` int(11) NOT NULL,
  `url` varchar(500) NOT NULL,
  `prediction` varchar(20) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `fk_sender` (`sender_id`),
  KEY `fk_receiver` (`receiver_id`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=23 ;

--
-- Dumping data for table `malware_links`
--

INSERT INTO `malware_links` (`id`, `sender_id`, `receiver_id`, `url`, `prediction`, `created_at`) VALUES
(22, 7, 6, 'br-icloud.com.br', 'phishing', '2026-03-11 22:27:04');

-- --------------------------------------------------------

--
-- Table structure for table `requests`
--

CREATE TABLE IF NOT EXISTS `requests` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `rid` int(11) NOT NULL,
  `rname` varchar(50) NOT NULL,
  `fileid` int(11) NOT NULL,
  `ownerid` int(11) NOT NULL,
  `status` varchar(50) NOT NULL,
  `skey` varchar(5) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=5 ;

--
-- Dumping data for table `requests`
--

INSERT INTO `requests` (`id`, `rid`, `rname`, `fileid`, `ownerid`, `status`, `skey`) VALUES
(2, 4, 'Devadharshini', 10, 5, 'allowed', '123'),
(3, 4, 'Devadharshini', 11, 5, 'allowed', '12345'),
(4, 7, 'kani', 12, 6, 'allowed', '123');

-- --------------------------------------------------------

--
-- Table structure for table `server_location`
--

CREATE TABLE IF NOT EXISTS `server_location` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `latitude` varchar(50) DEFAULT NULL,
  `longitude` varchar(50) DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=2 ;

--
-- Dumping data for table `server_location`
--

INSERT INTO `server_location` (`id`, `latitude`, `longitude`, `updated_at`) VALUES
(1, '10.9687', '76.9463', '2026-03-12 12:08:16');

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

CREATE TABLE IF NOT EXISTS `user` (
  `uid` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `password` varchar(15) NOT NULL,
  `status` varchar(15) NOT NULL,
  `email` varchar(255) DEFAULT NULL,
  `pattern_id` varchar(5) DEFAULT NULL,
  PRIMARY KEY (`uid`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=8 ;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`uid`, `name`, `password`, `status`, `email`, `pattern_id`) VALUES
(6, 'deva ', '2002', 'allowed', 'devawrk0@gmail.com', '8'),
(7, 'kani', '1999', 'allowed', 'kani@gmail.com', '6');

--
-- Constraints for dumped tables
--

--
-- Constraints for table `malware_links`
--
ALTER TABLE `malware_links`
  ADD CONSTRAINT `fk_receiver` FOREIGN KEY (`receiver_id`) REFERENCES `user` (`uid`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_sender` FOREIGN KEY (`sender_id`) REFERENCES `user` (`uid`) ON DELETE CASCADE ON UPDATE CASCADE;
