# -*- coding: UTF-8 -*-
# wifiInfo.py
# um extra para obter dados da rede wifi e teste de velocidade.
# Author: Francisco Figueiredo <farfpt@gmail.com>
# Copyright 2026

import subprocess
import socket
import ui
from logHandler import log
import globalPluginHandler
import core
import gui
import wx
import tones
import threading
from scriptHandler import script
import addonHandler
addonHandler.initTranslation()
import ctypes
from ctypes import wintypes

# ===========================
# Dependências Opcionais
# ===========================

# psutil para detecção rápida de interfaces
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

# requests para IP externo
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# Teste de velocidade Cloudflare em Python (sem executável externo)
SPEEDTEST_AVAILABLE = True

# ===========================
# Native WiFi API (Windows)
# ===========================

# Constantes para Native WiFi API
WLAN_API_VERSION = 2
ERROR_SUCCESS = 0
WLAN_PROFILE_GET_PLAINTEXT_KEY = 0x4  # Flag para obter password em texto claro

# GUID structure
class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", wintypes.BYTE * 8)
    ]

# WLAN_INTERFACE_INFO structure
class WLAN_INTERFACE_INFO(ctypes.Structure):
    _fields_ = [
        ("InterfaceGuid", GUID),
        ("strInterfaceName", wintypes.WCHAR * 256),
        ("isState", wintypes.DWORD)
    ]

# WLAN_INTERFACE_INFO_LIST structure
class WLAN_INTERFACE_INFO_LIST(ctypes.Structure):
    _fields_ = [
        ("dwNumberOfItems", wintypes.DWORD),
        ("dwIndex", wintypes.DWORD),
        ("InterfaceInfo", WLAN_INTERFACE_INFO * 1)
    ]

# WLAN_RAW_DATA structure para SSID
class WLAN_RAW_DATA(ctypes.Structure):
    _fields_ = [
        ("dwDataSize", wintypes.DWORD),
        ("DataBlob", ctypes.POINTER(wintypes.BYTE))
    ]

# DOT11_SSID structure
class DOT11_SSID(ctypes.Structure):
    _fields_ = [
        ("uSSIDLength", wintypes.ULONG),
        ("ucSSID", wintypes.BYTE * 32)
    ]

# WLAN_ASSOCIATION_ATTRIBUTES structure
class WLAN_ASSOCIATION_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("dot11Ssid", DOT11_SSID),
        ("dot11BssType", wintypes.DWORD),
        ("dot11PhyType", wintypes.DWORD),
        ("uDot11PhyIndex", wintypes.ULONG),
        ("wlanSignalQuality", wintypes.LONG),
        ("ulRxRate", wintypes.ULONG),
        ("ulTxRate", wintypes.ULONG)
    ]

# WLAN_SECURITY_ATTRIBUTES structure
class WLAN_SECURITY_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("bSecurityEnabled", wintypes.BOOL),
        ("bOneXEnabled", wintypes.BOOL),
        ("dot11AuthAlgorithm", wintypes.DWORD),
        ("dot11CipherAlgorithm", wintypes.DWORD)
    ]

# WLAN_CONNECTION_ATTRIBUTES structure
class WLAN_CONNECTION_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("isState", wintypes.DWORD),
        ("wlanConnectionMode", wintypes.DWORD),
        ("strProfileName", wintypes.WCHAR * 256),
        ("wlanAssociationAttributes", WLAN_ASSOCIATION_ATTRIBUTES),
        ("wlanSecurityAttributes", WLAN_SECURITY_ATTRIBUTES)
    ]

# Carregar wlanapi.dll
try:
    wlanapi = ctypes.WinDLL('wlanapi.dll')
    WLAN_AVAILABLE = True

    # Definir funções da API
    wlanapi.WlanOpenHandle.restype = wintypes.DWORD
    wlanapi.WlanOpenHandle.argtypes = [
        wintypes.DWORD,  # dwClientVersion
        wintypes.LPVOID,  # pReserved
        wintypes.LPDWORD,  # pdwNegotiatedVersion
        wintypes.LPHANDLE  # phClientHandle
    ]

    wlanapi.WlanEnumInterfaces.restype = wintypes.DWORD
    wlanapi.WlanEnumInterfaces.argtypes = [
        wintypes.HANDLE,  # hClientHandle
        wintypes.LPVOID,  # pReserved
        wintypes.LPVOID  # ppInterfaceList
    ]

    wlanapi.WlanQueryInterface.restype = wintypes.DWORD
    wlanapi.WlanQueryInterface.argtypes = [
        wintypes.HANDLE,  # hClientHandle
        ctypes.POINTER(GUID),  # pInterfaceGuid
        wintypes.DWORD,  # OpCode
        wintypes.LPVOID,  # pReserved
        wintypes.LPDWORD,  # pdwDataSize
        wintypes.LPVOID,  # ppData
        wintypes.LPVOID  # pWlanOpcodeValueType
    ]

    # WlanGetProfile para obter password
    wlanapi.WlanGetProfile.restype = wintypes.DWORD
    wlanapi.WlanGetProfile.argtypes = [
        wintypes.HANDLE,  # hClientHandle
        ctypes.POINTER(GUID),  # pInterfaceGuid
        wintypes.LPCWSTR,  # strProfileName
        wintypes.LPVOID,  # pReserved
        wintypes.LPVOID,  # pstrProfileXML (pointer)
        wintypes.LPDWORD,  # pdwFlags
        wintypes.LPDWORD  # pdwGrantedAccess
    ]

    wlanapi.WlanFreeMemory.restype = None
    wlanapi.WlanFreeMemory.argtypes = [wintypes.LPVOID]

    wlanapi.WlanCloseHandle.restype = wintypes.DWORD
    wlanapi.WlanCloseHandle.argtypes = [
        wintypes.HANDLE,  # hClientHandle
        wintypes.LPVOID  # pReserved
    ]

except Exception:
    WLAN_AVAILABLE = False


# ===========================
# IP Helper API (Windows)
# ===========================

# Constantes para GetIpForwardTable
ERROR_SUCCESS = 0

# MIB_IPFORWARDROW structure
class MIB_IPFORWARDROW(ctypes.Structure):
    _fields_ = [
        ("dwForwardDest", wintypes.DWORD),
        ("dwForwardMask", wintypes.DWORD),
        ("dwForwardPolicy", wintypes.DWORD),
        ("dwForwardNextHop", wintypes.DWORD),
        ("dwForwardIfIndex", wintypes.DWORD),
        ("dwForwardType", wintypes.DWORD),
        ("dwForwardProto", wintypes.DWORD),
        ("dwForwardAge", wintypes.DWORD),
        ("dwForwardNextHopAS", wintypes.DWORD),
        ("dwForwardMetric1", wintypes.DWORD),
        ("dwForwardMetric2", wintypes.DWORD),
        ("dwForwardMetric3", wintypes.DWORD),
        ("dwForwardMetric4", wintypes.DWORD),
        ("dwForwardMetric5", wintypes.DWORD)
    ]

# Carregar iphlpapi.dll
try:
    iphlpapi = ctypes.WinDLL('iphlpapi.dll')
    IPHELPER_AVAILABLE = True

    iphlpapi.GetIpForwardTable.restype = wintypes.ULONG
    iphlpapi.GetIpForwardTable.argtypes = [
        wintypes.LPVOID,  # pIpForwardTable
        wintypes.LPDWORD,  # pdwSize
        wintypes.BOOL  # bOrder
    ]

except Exception:
    IPHELPER_AVAILABLE = False


def obter_gateway_nativa(interface_nome):
    """Usa IP Helper API para obter gateway sem netsh.
    Retorna o gateway IP como string ou None.
    """
    if not IPHELPER_AVAILABLE or not interface_nome:
        return None

    try:
        # Primeira chamada para obter tamanho
        size = wintypes.DWORD(0)
        ret = iphlpapi.GetIpForwardTable(None, ctypes.byref(size), False)

        if ret != 122:  # ERROR_INSUFFICIENT_BUFFER
            return None

        # Alocar buffer
        buffer = ctypes.create_string_buffer(size.value)

        # Segunda chamada para obter dados
        ret = iphlpapi.GetIpForwardTable(buffer, ctypes.byref(size), False)

        if ret != ERROR_SUCCESS:
            return None

        # Obter número de entradas
        num_entries_ptr = ctypes.cast(buffer, ctypes.POINTER(wintypes.DWORD))
        num_entries = num_entries_ptr.contents.value

        # Ponteiro para a primeira entrada (após DWORD)
        buffer_addr = ctypes.addressof(buffer)
        first_row_addr = buffer_addr + ctypes.sizeof(wintypes.DWORD)
        first_row_ptr = ctypes.cast(first_row_addr, ctypes.POINTER(MIB_IPFORWARDROW))

        # Procurar rota default (0.0.0.0/0) com menor métrica
        best_gateway = None
        best_metric = float('inf')

        for i in range(num_entries):
            row = first_row_ptr[i]

            # Dest 0.0.0.0 e Mask 0.0.0.0 = rota default
            if row.dwForwardDest == 0 and row.dwForwardMask == 0:
                # Verificar métrica
                metric = row.dwForwardMetric1
                if metric < best_metric and row.dwForwardNextHop != 0:
                    best_metric = metric
                    # Converter DWORD (little-endian) para IP
                    import socket
                    ip_bytes = row.dwForwardNextHop.to_bytes(4, byteorder='little')
                    best_gateway = socket.inet_ntoa(ip_bytes)

        return best_gateway

    except Exception:
        return None


def obter_ssid_nativa():
    """Usa Native WiFi API para obter SSID sem netsh (não precisa de serviços de localização)."""
    if not WLAN_AVAILABLE:
        return None

    try:
        h_client = wintypes.HANDLE()
        dw_version = wintypes.DWORD()
        result = wintypes.DWORD()

        # Abrir handle para WLAN API
        ret = wlanapi.WlanOpenHandle(
            WLAN_API_VERSION,
            None,
            ctypes.byref(dw_version),
            ctypes.byref(h_client)
        )

        if ret != ERROR_SUCCESS:
            return None

        # Enumerar interfaces
        ptr_if_list = wintypes.LPVOID()
        ret = wlanapi.WlanEnumInterfaces(
            h_client,
            None,
            ctypes.byref(ptr_if_list)
        )

        if ret != ERROR_SUCCESS:
            wlanapi.WlanCloseHandle(h_client, None)
            return None

        try:
            # Converter ponteiro para estrutura
            if_list = ctypes.cast(ptr_if_list, ctypes.POINTER(WLAN_INTERFACE_INFO_LIST))
            ssid = None

            # Iterar pelas interfaces
            for i in range(if_list.contents.dwNumberOfItems):
                # Acessar cada interface
                interface_ptr = ctypes.cast(
                    ctypes.addressof(if_list.contents.InterfaceInfo) + i * ctypes.sizeof(WLAN_INTERFACE_INFO),
                    ctypes.POINTER(WLAN_INTERFACE_INFO)
                )

                # Query interface connection attributes
                ptr_data = wintypes.LPVOID()
                dw_data_size = wintypes.DWORD()

                ret = wlanapi.WlanQueryInterface(
                    h_client,
                    ctypes.byref(interface_ptr.contents.InterfaceGuid),
                    7,  # wlan_intf_opcode_current_connection
                    None,
                    ctypes.byref(dw_data_size),
                    ctypes.byref(ptr_data),
                    None
                )

                if ret == ERROR_SUCCESS:
                    # Converter para WLAN_CONNECTION_ATTRIBUTES
                    conn_attrs = ctypes.cast(ptr_data, ctypes.POINTER(WLAN_CONNECTION_ATTRIBUTES))

                    # Verificar se está conectado
                    if conn_attrs.contents.isState == 1:  # wlan_interface_state_connected
                        # Extrair SSID
                        ssid_len = conn_attrs.contents.wlanAssociationAttributes.dot11Ssid.uSSIDLength
                        if ssid_len > 0:
                            ssid_bytes = bytearray(conn_attrs.contents.wlanAssociationAttributes.dot11Ssid.ucSSID)[:ssid_len]
                            ssid = ssid_bytes.decode('utf-8', errors='ignore')
                            break

                    wlanapi.WlanFreeMemory(ptr_data)
                    if ssid:
                        break

            return ssid

        finally:
            wlanapi.WlanFreeMemory(ptr_if_list)
            wlanapi.WlanCloseHandle(h_client, None)

    except Exception:
        return None


def obter_password_nativa(ssid):
    """Usa Native WiFi API para obter password sem netsh.
    Retorna a password em texto claro ou None se falhar.
    """
    if not WLAN_AVAILABLE or not ssid:
        return None

    try:
        h_client = wintypes.HANDLE()
        dw_version = wintypes.DWORD()

        # Abrir handle para WLAN API
        ret = wlanapi.WlanOpenHandle(
            WLAN_API_VERSION,
            None,
            ctypes.byref(dw_version),
            ctypes.byref(h_client)
        )

        if ret != ERROR_SUCCESS:
            return None

        # Enumerar interfaces para encontrar a GUID
        ptr_if_list = wintypes.LPVOID()
        ret = wlanapi.WlanEnumInterfaces(
            h_client,
            None,
            ctypes.byref(ptr_if_list)
        )

        if ret != ERROR_SUCCESS:
            wlanapi.WlanCloseHandle(h_client, None)
            return None

        try:
            if_list = ctypes.cast(ptr_if_list, ctypes.POINTER(WLAN_INTERFACE_INFO_LIST))
            interface_guid = None

            # Iterar pelas interfaces
            for i in range(if_list.contents.dwNumberOfItems):
                interface_ptr = ctypes.cast(
                    ctypes.addressof(if_list.contents.InterfaceInfo) + i * ctypes.sizeof(WLAN_INTERFACE_INFO),
                    ctypes.POINTER(WLAN_INTERFACE_INFO)
                )

                # Query interface connection attributes para verificar o SSID
                ptr_data = wintypes.LPVOID()
                dw_data_size = wintypes.DWORD()

                ret = wlanapi.WlanQueryInterface(
                    h_client,
                    ctypes.byref(interface_ptr.contents.InterfaceGuid),
                    7,  # wlan_intf_opcode_current_connection
                    None,
                    ctypes.byref(dw_data_size),
                    ctypes.byref(ptr_data),
                    None
                )

                if ret == ERROR_SUCCESS:
                    conn_attrs = ctypes.cast(ptr_data, ctypes.POINTER(WLAN_CONNECTION_ATTRIBUTES))

                    if conn_attrs.contents.isState == 1:  # wlan_interface_state_connected
                        ssid_len = conn_attrs.contents.wlanAssociationAttributes.dot11Ssid.uSSIDLength
                        if ssid_len > 0:
                            ssid_bytes = bytearray(conn_attrs.contents.wlanAssociationAttributes.dot11Ssid.ucSSID)[:ssid_len]
                            current_ssid = ssid_bytes.decode('utf-8', errors='ignore')

                            # Verificar se é o SSID que procuramos
                            if current_ssid == ssid:
                                interface_guid = interface_ptr.contents.InterfaceGuid
                                wlanapi.WlanFreeMemory(ptr_data)
                                break

                    wlanapi.WlanFreeMemory(ptr_data)

            if not interface_guid:
                return None

            # Obter profile XML
            ptr_xml = wintypes.LPVOID()
            dw_flags = wintypes.DWORD(WLAN_PROFILE_GET_PLAINTEXT_KEY)  # Obter password em texto claro
            dw_granted_access = wintypes.DWORD()

            ret = wlanapi.WlanGetProfile(
                h_client,
                ctypes.byref(interface_guid),
                ssid,  # strProfileName
                None,
                ctypes.byref(ptr_xml),
                ctypes.byref(dw_flags),
                ctypes.byref(dw_granted_access)
            )

            if ret != ERROR_SUCCESS:
                return None

            try:
                # Converter XML para string
                xml_str = ctypes.wstring_at(ptr_xml)

                # Parse XML para extrair a password
                import re
                match = re.search(r'<keyMaterial>(.+?)</keyMaterial>', xml_str)
                if match:
                    return match.group(1)

            finally:
                wlanapi.WlanFreeMemory(ptr_xml)

            return None

        finally:
            wlanapi.WlanFreeMemory(ptr_if_list)
            wlanapi.WlanCloseHandle(h_client, None)

    except Exception:
        return None

# ===========================
# Funções de Rede Básicas
# ===========================

def run_process(command, capture_output=True, text=True, timeout=None):
    """Executa um comando sem criar janela que roube foco.
    Usa STARTUPINFO com SW_HIDE e CREATE_NO_WINDOW para evitar janelas visíveis.
    """
    # Esconder janela do console no Windows
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startupinfo.wShowWindow = subprocess.SW_HIDE

    # Combinação de flags para garantir que nenhuma janela aparece
    creationflags = subprocess.CREATE_NO_WINDOW

    if timeout:
        return subprocess.run(
            command,
            capture_output=capture_output,
            text=text,
            timeout=timeout,
            startupinfo=startupinfo,
            creationflags=creationflags
        )
    else:
        return subprocess.run(
            command,
            capture_output=capture_output,
            text=text,
            startupinfo=startupinfo,
            creationflags=creationflags
        )


def obter_ssid_atual():
    """Usa Native WiFi API para obter SSID (não precisa de serviços de localização)."""
    return obter_ssid_nativa()


def obter_password_wifi(ssid):
    """Usa Native WiFi API para obter password (não precisa de serviços de localização)."""
    return obter_password_nativa(ssid)


def obter_ip_externo():
    """IP público IPv4 via serviço externo."""
    if not REQUESTS_AVAILABLE:
        return _("requests não disponível")
    try:
        resp = requests.get("https://ipv4.icanhazip.com", timeout=5)
        resp.raise_for_status()
        ip = resp.text.strip()
        if ip.count(".") == 3:
            return ip
        return _("Desconhecido")
    except Exception:
        return _("Desconhecido")


# ===========================
# Funções Melhoradas (rede.py)
# ===========================

def detectar_tipo_conexao(nome_interface):
    """Detecta o tipo de conexão baseado no nome da interface.
    Retorna: "wifi", "ethernet", ou "desconhecido"
    """
    if not nome_interface:
        return "desconhecido"

    nome_lower = nome_interface.lower()

    # Interfaces virtuais a ignorar (WSL, Hyper-V, VMware, VirtualBox, etc.)
    virtual_keywords = [
        "wsl", "hyper-v", "vmware", "virtualbox", "vbox", "virtual",
        "docker", "bridge", "tap", "tunnel", "vpn", "bluetooth",
        "loopback", "teredo", "isatap"
    ]

    # Verificar se é uma interface virtual
    for keyword in virtual_keywords:
        if keyword in nome_lower:
            return "virtual"

    # Palavras-chave comuns para Wi-Fi
    wifi_keywords = ["wi-fi", "wifi", "wireless", "wlan", "802.11", "sem fio"]

    # Palavras-chave comuns para Ethernet
    ethernet_keywords = ["ethernet", "local area", "conexão local", "lan"]

    for keyword in wifi_keywords:
        if keyword in nome_lower:
            return "wifi"

    for keyword in ethernet_keywords:
        if keyword in nome_lower:
            return "ethernet"

    return "desconhecido"


def obter_interfaces_ativas():
    """Retorna todas as interfaces de rede ativas com seus IPs IPv4.
    Usa psutil para performance superior.
    """
    if not PSUTIL_AVAILABLE:
        return {}

    interfaces = {}
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()

        for nome, addrs_lista in addrs.items():
            # Verificar se interface está ativa
            if nome in stats and stats[nome].isup:
                # Buscar IPv4
                ipv4 = None
                for addr in addrs_lista:
                    if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                        ipv4 = addr.address
                        break

                if ipv4:
                    interfaces[nome] = {
                        "ipv4": ipv4,
                        "speed": stats[nome].speed,
                        "duplex": stats[nome].duplex
                    }
    except Exception:
        pass

    return interfaces


def obter_interface_wifi():
    """Detecta e retorna o nome da interface Wi-Fi ativa.
    Usa psutil para performance superior.
    """
    if not PSUTIL_AVAILABLE:
        return None

    interfaces = obter_interfaces_ativas()

    for nome, info in interfaces.items():
        tipo = detectar_tipo_conexao(nome)
        if tipo == "wifi":
            return nome

    # Se não encontrou Wi-Fi específico, retorna a primeira ativa
    if interfaces:
        return list(interfaces.keys())[0]

    return None


def obter_ipv6_interface(interface_nome):
    """Obtém endereços IPv6 de uma interface usando psutil.
    Retorna uma lista de endereços IPv6 (pode ser vazia).
    """
    if not interface_nome or not PSUTIL_AVAILABLE:
        return []

    try:
        addrs = psutil.net_if_addrs()

        if interface_nome not in addrs:
            return []

        ipv6_list = []
        for addr in addrs[interface_nome]:
            # AF_INET6 é IPv6
            if addr.family == socket.AF_INET6:
                # Ignorar endereços loopback e link-local
                if not addr.address.startswith("::") and not addr.address.startswith("fe80"):
                    ipv6_list.append(addr.address)

        return ipv6_list

    except Exception:
        return []


def obter_ipv4_e_gateway_psutil(interface_nome):
    """Obtém IPv4, IPv6 e gateway usando APIs nativas (muito mais rápido que netsh)."""
    if not interface_nome:
        return _("Desconhecido"), _("Desconhecido"), []

    if not PSUTIL_AVAILABLE:
        return _("Desconhecido"), _("Desconhecido"), []

    try:
        addrs = psutil.net_if_addrs()

        # Buscar IPv4 da interface
        ipv4 = _("Desconhecido")
        if interface_nome in addrs:
            for addr in addrs[interface_nome]:
                if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                    ipv4 = addr.address
                    break

        # Buscar IPv6
        ipv6_list = obter_ipv6_interface(interface_nome)

        # Obter gateway via IP Helper API
        gateway = obter_gateway_nativa(interface_nome)
        if not gateway:
            gateway = _("Desconhecido")

        return ipv4, gateway, ipv6_list

    except Exception:
        return _("Desconhecido"), _("Desconhecido"), []


def obter_ipv4_e_gateway(interface_nome):
    """Obtém IPv4, gateway e lista de IPv6. Usa psutil se disponível."""
    return obter_ipv4_e_gateway_psutil(interface_nome)


def obter_nome_interface_wifi():
    """Descobre o nome da interface associada ao Wi-Fi."""
    return obter_interface_wifi()


def obter_estado_placa():
    """Retorna o estado da placa de rede.
    Retorna um dict com:
        - estado: "ativa_conectada", "ativa_desconectada", "desativada", "inexistente"
        - tipo: "wifi", "ethernet", "desconhecido"
        - nome: nome da interface
        - mensagem: mensagem descritiva para o usuário
    """
    if not PSUTIL_AVAILABLE:
        # Fallback: tenta obter SSID para verificar se está conectado
        ssid = obter_ssid_atual()
        if ssid:
            return {
                "estado": "ativa_conectada",
                "tipo": "wifi",
                "nome": obter_nome_interface_wifi(),
                "mensagem": _("Placa de rede ativa e ligada.")
            }
        return {
            "estado": "desconhecido",
            "tipo": "desconhecido",
            "nome": None,
            "mensagem": _("psutil não disponível - estado da placa desconhecido")
        }

    try:
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()

        # Primeiro, procurar por uma interface ATIVA e CONECTADA (com IPv4)
        for nome in stats.keys():
            tipo = detectar_tipo_conexao(nome)

            if tipo == "virtual":
                continue  # Ignorar interfaces virtuais (WSL, Hyper-V, etc.)

            if tipo in ["wifi", "ethernet"]:
                interface_stats = stats[nome]
                interface_addrs = addrs.get(nome, [])

                # Verificar se está ativa
                if not interface_stats.isup:
                    continue  # Pular para próxima interface

                # Verificar se tem IPv4 válido
                tem_ipv4 = False
                for addr in interface_addrs:
                    if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                        tem_ipv4 = True
                        break

                if tem_ipv4:
                    # Encontrou uma interface ativa e conectada!
                    return {
                        "estado": "ativa_conectada",
                        "tipo": tipo,
                        "nome": nome,
                        "mensagem": _("Placa de rede ativa e ligada.")
                    }

        # Se chegou aqui, não encontrou nenhuma interface ativa e conectada
        # Verificar se há alguma interface ativa mas desconectada
        for nome in stats.keys():
            tipo = detectar_tipo_conexao(nome)

            if tipo == "virtual":
                continue  # Ignorar interfaces virtuais

            if tipo in ["wifi", "ethernet"]:
                interface_stats = stats[nome]
                interface_addrs = addrs.get(nome, [])

                # Verificar se está ativa
                if interface_stats.isup:
                    # Está ativa mas não tem IPv4 (desconectada)
                    return {
                        "estado": "ativa_desconectada",
                        "tipo": tipo,
                        "nome": nome,
                        "mensagem": _("A placa de rede ") + f"({tipo.upper()}) " + _("está ativa mas não ligada.\nLigue-se a uma rede.")
                    }

        # Se chegou aqui, verificar se há alguma interface desativada
        for nome in stats.keys():
            tipo = detectar_tipo_conexao(nome)

            if tipo == "virtual":
                continue  # Ignorar interfaces virtuais

            if tipo in ["wifi", "ethernet"]:
                interface_stats = stats[nome]

                if not interface_stats.isup:
                    # Encontrou interface desativada
                    return {
                        "estado": "desativada",
                        "tipo": tipo,
                        "nome": nome,
                        "mensagem": _("A placa de rede ") + f"({tipo.upper()}) " + _("está desativada.\nAtive-a nas definições de rede.")
                    }

        # Não encontrou interface Wi-Fi ou Ethernet
        return {
            "estado": "inexistente",
            "tipo": "desconhecido",
            "nome": None,
            "mensagem": _("Não foi possível encontrar uma placa de rede Wi-Fi ou Ethernet.\nVerifique se o hardware está instalado.")
        }

    except Exception:
        return {
            "estado": "erro",
            "tipo": "desconhecido",
            "nome": None,
            "mensagem": _("Erro ao verificar estado da placa de rede.")
        }


# ===========================
# Funções de Teste de Velocidade
# ===========================

def executar_teste_velocidade(ip_publico=None):
    """Teste HTTPS experimental, sem executáveis ou bibliotecas adicionais."""
    import http.client
    import ipaddress
    import json
    import re
    import statistics
    import time
    import urllib.parse
    import urllib.request

    # Limites de duração e tráfego para evitar testes excessivos.
    host = "speed.cloudflare.com"
    deadline = time.monotonic() + 105
    conn = http.client.HTTPSConnection(host, timeout=8)
    colo = None
    operator = None
    headers = {"User-Agent": "wifiInfo/2.1.5", "Accept-Encoding": "identity",
               "Cache-Control": "no-cache"}

    def check_time():
        if time.monotonic() >= deadline:
            raise TimeoutError()

    def remember_colo(response):
        nonlocal colo
        ray = response.getheader("CF-Ray", "")
        code = ray.rsplit("-", 1)[-1].upper()
        if re.fullmatch(r"[A-Z]{3}", code):
            colo = code

    def request(method, path, body=None, max_bytes=0):
        """Retorna tempos de resposta, transferência e corpo limitado."""
        check_time()
        request_headers = dict(headers)
        if body is not None:
            request_headers["Content-Type"] = "application/octet-stream"
        # A latência HTTP deve excluir DNS, ligação TCP e negociação TLS.
        # Se o servidor fechou a ligação anterior, preparar a nova antes do cronómetro.
        if path == "/__down?bytes=0" and conn.sock is None:
            conn.connect()
        start = time.perf_counter()
        conn.request(method, path, body=body, headers=request_headers)
        with conn.getresponse() as resp:
            t_headers = time.perf_counter()
            remember_colo(resp)
            if resp.status != 200:
                raise OSError("HTTP %s" % resp.status)
            encoding = resp.getheader("Content-Encoding", "identity").lower()
            if encoding != "identity":
                raise ValueError("Unexpected content encoding")
            # Latência HTTP: preferir o tempo total declarado, caso exista.
            # Caso contrário, descontar todos os componentes de processamento cfSpeed.
            # O código público da Cloudflare documenta estes campos em Server-Timing.
            timing = resp.getheader("Server-Timing", "")
            combined = re.search(
                r"(?:^|,)\s*cfReq(?:uest)?Dur(?:ation)?\s*;\s*dur=([0-9]+(?:\.[0-9]+)?)",
                timing, re.IGNORECASE)
            components = re.findall(
                r"(?:^|,)\s*cfSpeed[a-zA-Z]*\s*;\s*dur=([0-9]+(?:\.[0-9]+)?)",
                timing, re.IGNORECASE)
            processing_ms = float(combined.group(1)) if combined and float(combined.group(1)) > 0 else sum(map(float, components))
            # Não tornar a latência negativa se os tempos do servidor forem imprecisos.
            latency = max(0.0, (t_headers - start) * 1000 - processing_ms)
            first = resp.read(1)
            t_first = time.perf_counter()
            total = len(first)
            # Guardar apenas os pequenos corpos de metadados; descartar dados de teste.
            chunks = [first] if max_bytes <= 65536 else None
            while total < max_bytes:
                check_time()
                chunk = resp.read(min(65536, max_bytes - total))
                if not chunk:
                    break
                total += len(chunk)
                if chunks is not None:
                    chunks.append(chunk)
            check_time()
            if resp.read(1):
                raise ValueError("Response exceeds the expected size")
            end = time.perf_counter()
            return latency, max(0.000001, end - t_first), max(0.000001, t_headers - start), total, b"".join(chunks) if chunks is not None else b""

    def percentile90(values):
        values = sorted(values)
        pos = (len(values)-1) * 0.9
        low = int(pos)
        high = min(low+1, len(values)-1)
        return values[low] + (values[high]-values[low]) * (pos-low)

    def bandwidth(upload):
        samples = []
        # Aumentar o tamanho apenas se as pequenas transferências forem demasiado rápidas.
        # Máximo de 83 MB em cada sentido, além de uma pequena resposta de confirmação.
        for size, count in ((1000000, 3), (10000000, 3), (25000000, 2)):
            durations = []
            payload = bytes(size) if upload else None
            for _sample in range(count):
                check_time()
                if upload:
                    result = request("POST", "/__up", payload, max_bytes=65536)
                    duration = result[2]
                else:
                    result = request("GET", "/__down?bytes=%d" % size, max_bytes=size)
                    if result[3] != size:
                        raise ValueError("Incomplete download")
                    duration = result[1]
                durations.append(duration)
                if duration >= 0.02:
                    samples.append((duration, size * 8 / duration / 1000000))
            if statistics.median(durations) >= 1:
                break
        # Preferir amostras sustentadas, evitando velocidades inflacionadas por buffers.
        sustained = [rate for duration, rate in samples if duration >= 0.3]
        if not sustained:
            sustained = [rate for duration, rate in samples]
        if not sustained:
            raise ValueError("No valid speed samples")
        return percentile90(sustained)

    def get_ripe_json(endpoint, resource):
        check_time()
        url = ("https://stat.ripe.net/data/" + endpoint + "/data.json?" +
               urllib.parse.urlencode({"resource": resource}))
        req = urllib.request.Request(url, headers={"User-Agent": "wifiInfo/2.1.5"})
        with urllib.request.urlopen(req, timeout=5) as response:
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ValueError("Unexpected RIPEstat response")
        data = json.loads(raw)
        return data.get("data", {})

    try:
        # Aquecer a ligação; medir a latência sem tráfego de teste.
        # O endpoint de zero bytes evita que o corpo influencie o RTT.
        request("GET", "/__down?bytes=0", max_bytes=0)
        pings = []
        for i in range(20):
            pings.append(request("GET", "/__down?bytes=0", max_bytes=0)[0])
        ping_latency = statistics.median(pings)
        ping_jitter = statistics.mean(abs(b-a) for a,b in zip(pings,pings[1:]))
        download_mbps = bandwidth(False)
        upload_mbps = bandwidth(True)

        # Metadados são opcionais; uma falha não invalida a medição.
        test_colo = colo
        try:
            raw = request("GET", "/meta", max_bytes=65536)[4]
            data = json.loads(raw)
            if isinstance(data, dict):
                org = data.get("asOrganization")
                if isinstance(org, str) and org.strip():
                    operator = " ".join(org.split())
                    asn = str(data.get("asn", ""))
                    if asn.isdigit():
                        operator += " (AS" + asn + ")"
                if not test_colo:
                    code = data.get("colo")
                    if isinstance(code, str) and re.fullmatch(r"[A-Z]{3}", code):
                        test_colo = code
        except Exception:
            pass
        finally:
            colo = test_colo

        # A fonte alternativa só recebe o IP público, nunca SSID ou palavra-passe.
        if not operator and ip_publico:
            try:
                address = ipaddress.ip_address(ip_publico.strip())
                if address.is_global:
                    info = get_ripe_json("network-info", str(address))
                    asns = info.get("asns", [])
                    if isinstance(asns, list) and len(asns) == 1 and str(asns[0]).isdigit():
                        asn = "AS" + str(asns[0])
                        overview = get_ripe_json("as-overview", asn)
                        holder = overview.get("holder")
                        if isinstance(holder, str) and holder.strip():
                            operator = " ".join(holder.split()) + " (" + asn + ")"
                        else:
                            operator = asn
            except Exception:
                pass

        server_name = "Cloudflare"
        if colo:
            city = {"LIS": _("Lisboa, Portugal"), "OPO": _("Porto, Portugal"),
                    "MAD": _("Madrid, Espanha"), "BCN": _("Barcelona, Espanha"),
                    "CDG": _("Paris, França"), "LHR": _("Londres, Reino Unido")}.get(colo)
            server_name += " - " + (city + " (" + colo + ")" if city else colo)
        resultado = (
            _("--- Teste de Velocidade ---\n\n")
            + _("Operador de Internet: ") + (operator or _("Não disponível")) + "\n"
            + _("Servidor de teste: ") + server_name + "\n"
            + _("Ping: ") + f"{ping_latency:.1f} " + _("ms") + " (" + _("Jitter: ") + f"{ping_jitter:.1f} " + _("ms") + ")\n\n"
            + _("Download: ") + f"{download_mbps:.1f} " + _("Mbps\n")
            + _("Upload: ") + f"{upload_mbps:.1f} " + _("Mbps\n")
        )
        return resultado
    except TimeoutError:
        return _("--- Teste de Velocidade ---\nTempo limite - o teste demorou muito.")
    except Exception:
        return None
    finally:
        conn.close()


# ===========================
# Classe Principal do Addon NVDA
# ===========================

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        self._toolsMenu = None
        self._menuItem = None
        self._terminated = False
        wx.CallAfter(self._initMenu)

    def _initMenu(self):
        if self._terminated:
            return
        try:
            tray = gui.mainFrame.sysTrayIcon
            self._toolsMenu = tray.toolsMenu
            self._menuItem = self._toolsMenu.Append(wx.ID_ANY, _("Obter dados da rede"))
            tray.Bind(wx.EVT_MENU, self._onNetworkInfo, self._menuItem)
        except Exception:
            log.exception(_("wifiInfo: erro ao criar a opção no menu Ferramentas"))

    def _onNetworkInfo(self, event):
        wx.CallAfter(self.script_info_rede, None)

    def terminate(self):
        self._terminated = True
        try:
            if self._menuItem is not None:
                gui.mainFrame.sysTrayIcon.Unbind(wx.EVT_MENU, handler=self._onNetworkInfo, source=self._menuItem)
                self._toolsMenu.Destroy(self._menuItem)
        except Exception:
            log.exception(_("wifiInfo: erro ao remover a opção do menu Ferramentas"))
        finally:
            super().terminate()

    @script(
        description=_("Mostra informações da rede e teste de velocidade"),
        category=_("Obter dados da rede"),
        gesture="kb:nvda+alt+n"
    )
    def script_info_rede(self, gesture):
        parar_sinal = threading.Event()
        worker_iniciado = False

        def sinal_processamento():
            while not parar_sinal.wait(1.0):
                try:
                    tones.beep(440, 100)
                except Exception:
                    return

        sinal = threading.Thread(target=sinal_processamento, daemon=True)
        sinal.start()

        def terminar_sinal():
            parar_sinal.set()
            sinal.join()

        try:
            # Beep para indicar início do processamento
            tones.beep(440, 100)

            # Primeiro verificar estado da placa
            estado_placa = obter_estado_placa()

            if estado_placa["estado"] != "ativa_conectada":
                # Placa desativada, desconectada ou inexistente
                terminar_sinal()
                ui.message(estado_placa["mensagem"])
                tones.beep(200, 100)
                return

            # Verificar se é Ethernet (não tem SSID/password)
            if estado_placa["tipo"] == "ethernet":
                nome_iface = estado_placa["nome"]
                ip_local, gateway, ipv6_list = obter_ipv4_e_gateway(nome_iface)
                ip_externo = obter_ip_externo()

                mensagem = (
                    _("Dados da rede Ethernet atual:\n\n")
                    + _("Tipo de ligação: Ethernet (cabo)\n")
                    + _("Interface: ") + f"{nome_iface}\n\n"
                    + _("Endereço IP v4 da máquina: ") + f"{ip_local}\n"
                    + _("Endereço IP v4 do gateway: ") + f"{gateway}\n"
                    + _("Endereço IP v4 externo: ") + f"{ip_externo}\n"
                )

                # Adicionar IPv6 se disponível
                if ipv6_list:
                    mensagem += "\n" + _("Endereço IP v6: ") + f"{ipv6_list[0]}\n"

            else:
                # É Wi-Fi - obter SSID e password
                ssid = obter_ssid_atual()
                if not ssid:
                    terminar_sinal()
                    ui.message(_("Não foi possível obter a rede Wi-Fi atual.\nVerifique se está ligado a uma rede."))
                    tones.beep(200, 100)
                    return

                password = obter_password_wifi(ssid)
                if not password:
                    password = _("Execute como administrador")

                nome_iface = estado_placa["nome"]
                ip_local, gateway, ipv6_list = obter_ipv4_e_gateway(nome_iface)
                ip_externo = obter_ip_externo()

                mensagem = (
                    _("Dados da rede Wi-Fi atual:\n\n")
                    + _("Nome da rede (SSID): ") + f"{ssid}\n"
                    + _("Palavra-passe: ") + f"{password}\n\n"
                    + _("Endereço IP v4 da máquina: ") + f"{ip_local}\n"
                    + _("Endereço IP v4 do gateway: ") + f"{gateway}\n"
                    + _("Endereço IP v4 externo: ") + f"{ip_externo}\n"
                )

                # Adicionar IPv6 se disponível
                if ipv6_list:
                    mensagem += "\n" + _("Endereço IP v6: ") + f"{ipv6_list[0]}\n"

            # Adicionar teste de velocidade se disponível
            if SPEEDTEST_AVAILABLE:
                # Executar teste de velocidade em background

                # Capturar todas as variáveis necessárias num dicionário
                worker_data = {
                    "estado_placa": estado_placa,
                    "nome_iface": nome_iface,
                    "ip_local": ip_local,
                    "gateway": gateway,
                    "ip_externo": ip_externo,
                    "ipv6_list": ipv6_list,
                    "ssid": ssid if estado_placa["tipo"] == "wifi" else None,
                    "password": password if estado_placa["tipo"] == "wifi" else None
                }

                def speedtest_worker(data):
                    try:
                        resultado_speedtest = executar_teste_velocidade(data.get("ip_externo"))

                        if resultado_speedtest:
                            # Construir mensagem final com informações de rede
                            if data["estado_placa"]["tipo"] == "ethernet":
                                mensagem_final = (
                                    _("Dados da rede Ethernet atual:\n\n")
                                    + _("Tipo de ligação: Ethernet (cabo)\n")
                                    + _("Interface: ") + f"{data['nome_iface']}\n\n"
                                    + _("Endereço IP v4 da máquina: ") + f"{data['ip_local']}\n"
                                    + _("Endereço IP v4 do gateway: ") + f"{data['gateway']}\n"
                                    + _("Endereço IP v4 externo: ") + f"{data['ip_externo']}\n"
                                )
                                if data["ipv6_list"]:
                                    mensagem_final += "\n" + _("Endereço IP v6: ") + f"{data['ipv6_list'][0]}\n"
                            else:
                                mensagem_final = (
                                    _("Dados da rede Wi-Fi atual:\n\n")
                                    + _("Nome da rede (SSID): ") + f"{data['ssid']}\n"
                                    + _("Palavra-passe: ") + f"{data['password']}\n\n"
                                    + _("Endereço IP v4 da máquina: ") + f"{data['ip_local']}\n"
                                    + _("Endereço IP v4 do gateway: ") + f"{data['gateway']}\n"
                                    + _("Endereço IP v4 externo: ") + f"{data['ip_externo']}\n"
                                )
                                if data["ipv6_list"]:
                                    mensagem_final += "\n" + _("Endereço IP v6: ") + f"{data['ipv6_list'][0]}\n"

                            mensagem_final += "\n\n" + resultado_speedtest

                            # Usar core.callLater para atualizar UI na thread principal
                            def mostrar_resultado():
                                ui.browseableMessage(
                                    message=mensagem_final,
                                    title=_("Informações da rede e Velocidade"),
                                    isHtml=False,
                                    copyButton=True,
                                    closeButton=True,
                                )
                                tones.beep(210, 200)

                            terminar_sinal()
                            core.callLater(0, mostrar_resultado)
                        else:
                            mensagem_erro = (
                                mensagem + "\n\n"
                                + _("Teste de velocidade não disponível ou falhou.")
                            )

                            def mostrar_erro():
                                ui.browseableMessage(
                                    message=mensagem_erro,
                                    title=_("Informações da rede"),
                                    isHtml=False,
                                    copyButton=True,
                                    closeButton=True,
                                )
                                tones.beep(200, 100)

                            terminar_sinal()
                            core.callLater(0, mostrar_erro)
                    except Exception:
                        pass  # Silenciar erros no speedtest
                    finally:
                        terminar_sinal()

                # Iniciar worker em background (daemon=False para não ser morto prematuramente)
                worker = threading.Thread(target=speedtest_worker, args=(worker_data,), daemon=False)
                worker.start()
                worker_iniciado = True
                return

            # Mostrar resultado sem teste de velocidade
            terminar_sinal()
            ui.browseableMessage(
                message=mensagem,
                title=_("Informações da rede"),
                isHtml=False,
                copyButton=True,
                closeButton=True,
            )
            tones.beep(440, 200)

        except Exception:
            terminar_sinal()
            ui.message(_("Erro ao obter informações da rede"))
            tones.beep(200, 100)
        finally:
            if not worker_iniciado:
                terminar_sinal()
