#!/usr/bin/python3
"""Example Wi-Fi networks, Bluetooth devices and power profiles for the screenshots. Nothing here is real."""
import subprocess, sys, time
import dbus
def template(name): return subprocess.Popen([sys.executable, '-m', 'dbusmock', '--system', '--template', name])
running = [template(t) for t in ('networkmanager', 'bluez5', 'upower_power_profiles_daemon')]; time.sleep(2)
bus = dbus.SystemBus()
def part(what, fn):
    try: fn()
    except Exception as e: print(what, 'failed:', repr(e), flush=True)
def wifi():
    nm = dbus.Interface(bus.get_object('org.freedesktop.NetworkManager', '/org/freedesktop/NetworkManager'), 'org.freedesktop.DBus.Mock')
    dev = nm.AddWiFiDevice('wlan0', 'wlan0', dbus.UInt32(100))
    aps = [nm.AddAccessPoint(dev, f'ap{i}', ssid, f'02:00:00:00:00:0{i}', dbus.UInt32(2), dbus.UInt32(5180), dbus.UInt32(540000), dbus.Byte(pct), dbus.UInt32(sec))
           for i, (ssid, pct, sec) in enumerate((('Home', 92, 0x100), ('Studio', 71, 0x100), ('Coffee Shop', 58, 0), ('Library', 37, 0x100), ('Guest', 22, 0)))]
    con = nm.AddWiFiConnection(dev, 'home', 'Home', 'wpa-psk'); nm.AddWiFiConnection(dev, 'studio', 'Studio', 'wpa-psk')
    nm.AddActiveConnection([dev], con, aps[0], 'home', dbus.UInt32(2))
    d = dbus.Interface(bus.get_object('org.freedesktop.NetworkManager', dev), 'org.freedesktop.DBus.Mock')
    d.AddProperty('org.freedesktop.NetworkManager.Device.Wireless', 'ActiveAccessPoint', dbus.ObjectPath(aps[0]))
def bluetooth():
    b = dbus.Interface(bus.get_object('org.bluez', '/'), 'org.bluez.Mock'); a = b.AddAdapter('hci0', 'nodots')
    for i, (name, icon, on) in enumerate((('Headphones', 'audio-headset', True), ('Keyboard', 'input-keyboard', True), ('Mouse', 'input-mouse', False), ('Game controller', 'input-gaming', False))):
        addr = f'02:00:00:00:01:0{i}'; p = b.AddDevice('hci0', addr, name); b.PairDevice('hci0', addr)
        if on: b.ConnectDevice('hci0', addr)
        dbus.Interface(bus.get_object('org.bluez', p), 'org.freedesktop.DBus.Mock').UpdateProperties('org.bluez.Device1', {'Icon': icon, 'Paired': True, 'Connected': dbus.Boolean(on)})
part('wifi', wifi); part('bluetooth', bluetooth); print('ready', flush=True)
for r in running: r.wait()
