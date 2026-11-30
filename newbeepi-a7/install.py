"""Install the A7 target on the pinned iStoreOS source tree."""
from pathlib import Path
import shutil
import sys

port = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
target = root / "target/linux/rockchip"
board_dts = "rk3576-newbeepi-a7.dts"
shutil.copyfile(port / board_dts, target / "dts/rk3576" / board_dts)
shutil.copyfile(port / "991-net-phy-yt8521-board-leds.patch", target / "patches-6.12" / "991-net-phy-yt8521-board-leds.patch")
with (target / "image/legacy.mk").open("a") as makefile:
    makefile.write("""
define Device/rockchip_rk3576-newbeepi-a7
$(call Device/Legacy/rk3576,$(1))
  DEVICE_VENDOR := NewBeePi
  DEVICE_MODEL := A7
  DEVICE_DTS := rk3576/rk3576-newbeepi-a7
  SUPPORTED_DEVICES := rockchip,rk3576-newbeepi-a7
  DEVICE_PACKAGES := kmod-gpio-pwm kmod-hwmon-pwmfan kmod-thermal kmod-nvme kmod-drm-rockchip kmod-fb kmod-aic8800s kmod-rknpu kmod-rk_vcodec
endef
TARGET_DEVICES += rockchip_rk3576-newbeepi-a7
""")

network = target / "armv8/base-files/etc/board.d/02_network"
entry = 'case "$board" in'
content = network.read_text()
assert entry in content
network.write_text(content.replace(entry, entry + """
	rockchip,rk3576-newbeepi-a7)
		ucidef_set_interfaces_lan_wan 'eth0' 'eth1'
		;;""", 1))

with (root / "feeds.conf.default").open("a") as feeds:
    feeds.write("\nsrc-git nas https://github.com/linkease/nas-packages.git;master\n")
    feeds.write("src-git nas_luci https://github.com/linkease/nas-packages-luci.git;main\n")
