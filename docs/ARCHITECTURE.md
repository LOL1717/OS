# AEGIS OS Architecture

## 1. Base System

Debian Stable with the upstream Linux kernel.

## 2. Desktop Environment

GNOME provides the desktop experience.

## 3. Security Layer

- AppArmor for mandatory access control
- nftables for network filtering
- Flatpak and Bubblewrap for application isolation
- LUKS2 for disk encryption

## 4. AEGIS Components

### Privacy Guardian
Central application permission management.

### Network Guardian
Default-deny network policy and connection monitoring.

### AEGIS Cells
Isolated and disposable application environments.

### AEGIS Control Center
Unified security management interface.

## 5. Design Principles

- Least privilege
- Privacy by default
- Explicit network permissions
- Local-first operation
- Transparent security decisions
