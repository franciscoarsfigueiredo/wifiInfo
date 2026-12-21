# Display network information in a window

## Information
* Authors: Francisco Figueiredo farfpt@gmail.com and Nuno Costa nrfcosta21@gmail.com

Francisco Figueiredo developed the add-on.

 Nuno Costa improved the code based on the wifiInfo add-on.
* Created on 26 January 2026
* Compatibility: NVDA version 2019.3 and later
* [Download the stable version](https://github.com/franciscoarsfigueiredo/wifiInfo/releases/latest/download/wifiInfo.nvda-addon)

## Overview
This add-on displays a window containing the current wireless network name, its password, the computer's IPv4 address, the gateway IPv4 address, the public IPv4 address and the IPv6 address. It also performs a network speed test.
The window also has two buttons: one to copy the text to the clipboard and one to close the window.
* The shortcut is NVDA+Alt+N. It can be changed in the Get network information category of the Input Gestures dialog. The function is also available in the NVDA Tools menu.

## Changes

Version 1.0
* Initial release

Version 2.0 
* Added IPv6 support

Added the speed test.

### Version 2.1

Added compatibility with NVDA 2026.1.

### Version 2.1.1

Stable version for NVDA 2026.

### Version 2.1.2

Added an intermittent beep while network information is being collected. It stops when processing finishes or an error interrupts it.

### Version 2.1.3

Added the Get network information option to the NVDA Tools menu and a category with the same name in Input Gestures. Fixed menu initialization to prevent add-on loading failures and added logging for menu-related errors. The NVDA+Alt+N shortcut and audible signal were retained.

### Version 2.1.4

Added English translations of messages and documentation. Unified the Portuguese documentation and translation folders under «pt», retaining Portuguese as the original language. All other features remain unchanged.

### Version 2.1.5

Experimental version: HTTPS speed test on Cloudflare’s network, implemented in Python without external executables. Reports ISP (when available), data center, unloaded HTTP latency, jitter, download and upload. Speeds are estimated using the 90th percentile of several transfers, capped at 83 MB in each direction; results may differ from the browser test. Packet loss is not measured. Cloudflare receives the public IP and measurement traffic; if necessary, the public IP is queried via RIPEstat to identify the ISP. Wi-Fi passwords and network names are not transmitted. Optional sharing of results is not performed. This version is for private testing only pending validation of service terms and functionality.

Latency is estimated as the median of 20 HTTPS requests with empty responses, subtracting server-reported processing time. Jitter is the mean absolute difference between consecutive samples. This is not ICMP ping and may differ from the browser.
