#!/usr/bin/env python3
"""Install the board port into a clean, pinned iStoreOS source tree."""
from pathlib import Path
import shutil
import sys

assets = Path(__file__).resolve().parent.parent
source = Path(sys.argv[1]).resolve()
with (source / 'feeds.conf.default').open('a') as feed_file:
    feed_file.write('\nsrc-git nas https://github.com/linkease/nas-packages.git;master\n')
    feed_file.write('src-git nas_luci https://github.com/linkease/nas-packages-luci.git;main\n')
images = source / 'target/linux/rockchip/image'
device = 'industio_ido-cm4-nano-b'
target = images / 'legacy.mk'
if f'define Device/{device}' in target.read_text():
    raise SystemExit('Port already present: use a clean source tree')
for path in (assets / 'dts').glob('*'):
    shutil.copyfile(path, source / 'target/linux/rockchip/dts/rk3568' / path.name)

# Mainline SoC DTS is used; do not inherit Legacy/rk3568 multimedia packages.
with target.open('a') as file:
    file.write('''
define Device/industio_ido-cm4-nano-b
$(call Device/Legacy,$(1))
  SOC := rk3568
  DEVICE_VENDOR := Industio
  DEVICE_MODEL := IDO-SOM3568 CM4-NANO-B (experimental)
  SUPPORTED_DEVICES := industio,ido-som3568-cm4-nano-b
  DEVICE_DTS := rk3568/rk3568-ido-som3568-cm4-nano-b
  UBOOT_DEVICE_NAME := easepi-rk3568-rk809
  BOOT_SCRIPT := ido-cm4
  DEVICE_PACKAGES := kmod-usb2 kmod-usb-ohci kmod-usb-storage kmod-usb-hid kmod-drm-rockchip kmod-fb
endef
TARGET_DEVICES += industio_ido-cm4-nano-b
''')
(images / 'legacy/ido-cm4.bootscript').write_text('''# Experimental board; RK809 reference U-Boot, not validated on this adapter.
test -n "${devtype}" || setenv devtype mmc
part uuid ${devtype} ${devnum}:2 uuid
setenv bootargs "console=ttyS2,1500000 console=tty1 earlycon=uart8250,mmio32,0xfe660000 root=PARTUUID=${uuid} rw rootwait"
load ${devtype} ${devnum}:1 ${fdt_addr_r} rockchip.dtb
load ${devtype} ${devnum}:1 ${kernel_addr_r} kernel.img
booti ${kernel_addr_r} - ${fdt_addr_r}
''')

# The default single-interface branch in 02_network already uses eth0 + DHCP.
# Retain it to avoid guessing a static LAN address or the upstream gateway.
defaults = source / 'files/etc/uci-defaults'
defaults.mkdir(parents=True, exist_ok=True)
(defaults / '99-ido-cm4').write_text('''#!/bin/sh
[ "$(cat /tmp/sysinfo/board_name)" = "industio,ido-som3568-cm4-nano-b" ] || exit 0
uci -q set network.lan.proto='dhcp'
uci -q set dhcp.lan.ignore='1'
uci -q set system.@system[0].hostname='iStoreOS-IDO-CM4'
uci commit network
uci commit dhcp
uci commit system
exit 0
''')
(defaults / '99-ido-cm4').chmod(0o755)
shutil.copyfile(assets / 'configs/ido-cm4.config', source / '.config')
print(f'Installed {device} into {source}')
