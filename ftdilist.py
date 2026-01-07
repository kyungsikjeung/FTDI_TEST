#zadig 설치 후, libusb32 드라이버로 변경 필요
from pyftdi.ftdi import Ftdi
Ftdi.show_devices()

from pyftdi.spi import SpiController
# Instantiate a SPI controller
spi = SpiController()

# Configure the first interface (IF/1) of the FTDI device as a SPI master
# FT4232H: /1=A, /2=B 만 MPSSE(SPI) 지원. /3=C, /4=D는 UART 전용
# BD0 CLK, BD1 MISO, BD2 MOSI, BD3 CS
spi.configure('ftdi://ftdi:4232:0:2/2')  # Channel B 사용

# Get a port to a SPI slave w/ /CS on A*BUS3 and SPI mode 0 @ 12MHz
slave = spi.get_port(cs=0, freq=12E6, mode=0)

# Request the JEDEC ID from the SPI slave
jedec_id = slave.exchange([0x9f], 3)

print("\n=== SPI Flash JEDEC ID ===")
print(f"Raw: {jedec_id.hex(' ').upper()}")
if len(jedec_id) == 3:
    mfr, mem_type, capacity = jedec_id
    print(f"Manufacturer ID: 0x{mfr:02X}")
    print(f"Memory Type:     0x{mem_type:02X}")
    print(f"Capacity:        0x{capacity:02X}")
    
    # 제조사 이름 매핑
    manufacturers = {
        0xEF: "Winbond", 0xC8: "GigaDevice", 0x20: "Micron/Numonyx",
        0x01: "Spansion", 0xBF: "SST", 0x1F: "Atmel", 0xC2: "Macronix",
        0x9D: "ISSI", 0x68: "Boya"
    }
    if mfr in manufacturers:
        print(f"→ {manufacturers[mfr]}")


