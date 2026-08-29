# community-data

# Community Data & Visioning Information System

An integrated platform designed for community value assessment, volunteer tracking, and multi-sector data analytics as part of the Community Information System (IAC Project).

## Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [User Workflows](#user-workflows)
- [License](#license)

---

## Overview

The **Community Data & Visioning System** facilitates the collection, analysis, and management of community values across public, private, and non-profit sectors. It provides a structured interface for coordinators to manage assessment cycles and for participants to evaluate community value statements using a weighted scoring model.

---

## Key Features

- **Multi-Sector Assessment Framework**: Evaluates values across Public, Private, and Community sectors through Individual, Corporate, Non-profit, and Government perspectives.
- **Weighted Scoring Model**: Utilizes a 7-point scale (`-5` to `+5`) with floating-point precision calculation and interactive scoring guides.
- **Coordinator Dashboard**: Real-time progress monitoring, assessment cycle management, and entry logging.
- **Participant Portal**: Sector-filtered assessment forms with single-submission enforcement per cycle.
- **Historical Analytics**: Trend evaluation across multi-year assessment cycles with comparative reporting.

---

## System Architecture

The system utilizes a 13-table relational schema linked to core volunteer and organization records:

| Table Name | Description |
| :--- | :--- |
| `facilities` | Master registry for community facilities |
| `visioning_sectors` | Core societal sectors (Public, Private, Community) |
| `visioning_perspectives` | Assessment perspectives (Individual, Corporate, etc.) |
| `visioning_values` | Value statements and percentage weights |
| `visioning_value_sectors` | Mapping between values and applicable sectors |
| `visioning_coordinators` | Coordinator permissions and role management |
| `visioning_participants` | Participant assignment and profile mappings |
| `visioning_cycles` | Assessment cycle scheduling and status |
| `visioning_entries` | Raw evaluation entries per participant |
| `visioning_history` | Archived assessment cycle data |
| `visioning_results` | Aggregated weighted scores and trend statistics |
| `visioning_workflow` | Step-by-step progress tracking for coordinators |
| `visioning_score_definitions` | Scoring guide definitions and documentation |

---

## Tech Stack

- **Backend**: Python, Flask (Blueprint Architecture)
- **Frontend**: HTML5, CSS3, JavaScript (ES6)
- **Database**: MySQL / SQLite

---

## Getting Started

### Prerequisites
- Python 3.8+

### Installation & Run

1. Clone the repository:
   ```bash
   git clone [https://github.com/Jeffy123-zhu/community-data.git](https://github.com/Jeffy123-zhu/community-data.git)
   cd community-data
