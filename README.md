# Secure IoT Gateway

A Zero Trust IoT Edge Gateway with Post-Quantum Cryptography (PQC).

## 1. Project Overview

This project aims to design and implement a secure IoT architecture based on Zero Trust principles and Post-Quantum Cryptography.

An Edge Gateway acts as the intermediate component between IoT devices and backend services. It will provide device authentication, access control and cryptographic operations.

Current milestone: Stage 1 - Infrastructure Implementation and Validation.

## 2. Architecture

The infrastructure consists of three services:

- **IoT Device:** Simulates a temperature sensor.
- **Edge Gateway:** Receives sensor measurements and forwards them to the backend.
- **Backend:** Receives and processes measurements.

## 3. Technologies

- Ubuntu Server
- Docker and Docker Compose
- Python 3.12
- FastAPI
- Uvicorn
- Linux networking

## 4. Security Measures

The current implementation includes:

- Network segmentation using separate Docker bridge networks.
- Restricted communication between IoT devices and backend services.
- Gateway-based communication between the IoT and backend networks.
- Non-root execution of containers.
- Read-only container filesystems.
- Dropped Linux capabilities.
- No-new-privileges security option.

## 5. Current Status

Stage 1 - Infrastructure Implementation and Validation: Completed.

The communication flow between the IoT Device, Gateway and Backend
has been successfully tested. Network segmentation and container
security configurations have also been validated.

## 6. Future Work

- Device identity and registration.
- Post-Quantum Cryptography integration using ML-KEM and ML-DSA.
- Zero Trust authentication and authorization.
- Device-specific access policies.
- Security and performance evaluation.

### Network Segmentation

| Network | Subnet | Components |
|---|---|---|
| IoT Network | 10.10.10.0/24 | IoT Device, Gateway |
| Backend Network | 10.10.30.0/24 | Gateway, Backend |

The Gateway is the only component connected to both networks. Direct communication between the IoT Device and Backend is blocked.

### Communication Flow

```text
IoT Device
10.10.10.10
     |
     v
Edge Gateway
10.10.10.2 / 10.10.30.2
     |
     v
Backend
10.10.30.10
