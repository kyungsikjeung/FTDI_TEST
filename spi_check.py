import sys
import argparse
from pyftdi.ftdi import Ftdi
from pyftdi.spi import SpiController


def list_ftdi_devices():
    print("=== pyftdi가 인식한 FTDI 디바이스(URL) ===")
    try:
        Ftdi.show_devices()
    except Exception as e:
        print(f"pyftdi 열람 중 오류: {e}")
        print("- Zadig에서 대상 장치의 드라이버를 libusb-win32로 교체했는지 확인")
        print("- 반드시 Composite Parent(Interface가 아닌 상위)를 선택")
        print("- 드라이버 교체 후 USB를 뺐다 꽂거나 재부팅")


def build_url(serial: str | None, iface: int) -> str:
    # iface: 1(A), 2(B), 3(C), 4(D)
    # 4232H 기준 SPI는 A/B(MPSSE)에서만 동작
    if serial:
        # 모델을 특정하지 않고 시리얼만으로 고정하는 방법
        return f"ftdi://::/{iface}?serial={serial}"
    # 첫 번째 매칭 장치의 지정 인터페이스 사용
    return f"ftdi://::/{iface}"


def read_jedec_id(url: str):
    print(f"\nSPI 열기: {url}")
    ctrl = SpiController()
    try:
        ctrl.configure(url)
        spi = ctrl.get_port(cs=0, freq=1_000_000, mode=0)
        # JEDEC ID (0x9F) 읽기: Manufacturer, Memory Type, Capacity (3바이트)
        out = bytes([0x9F])
        resp = spi.exchange(out, 3)
        print("JEDEC ID:", resp.hex(" ").upper())
    finally:
        try:
            ctrl.terminate()
        except Exception:
            pass


def main(argv=None):
    p = argparse.ArgumentParser(description="FTDI SPI quick check (pyftdi)")
    p.add_argument("--list", action="store_true", help="장치 URL 목록만 출력")
    p.add_argument("--url", help="전체 FTDI URL을 직접 지정 (예: ftdi://ftdi:4232:0:2/2)")
    p.add_argument("--serial", help="FTDI 시리얼로 안정적 선택 (USB 포트 변경 무관)")
    p.add_argument("--iface", type=int, default=1, choices=[1, 2, 3, 4], help="인터페이스 번호: 1=A, 2=B, 3=C, 4=D")
    args = p.parse_args(argv)

    list_ftdi_devices()

    if args.list:
        return 0

    if args.iface in (3, 4):
        print("경고: FT4232H는 일반적으로 A/B(1/2)만 MPSSE 지원 → SPI는 1 또는 2 권장")

    if args.url:
        url = args.url
    else:
        url = build_url(args.serial, args.iface)
    try:
        read_jedec_id(url)
    except Exception as e:
        print(f"\nSPI 통신 실패: {e}")
        print("확인 사항:")
        print("- 대상 FTDI 장치의 A/B 인터페이스에 SPI 대상이 연결되어 있는지")
        print("- Zadig로 해당 장치를 libusb-win32로 교체했는지 (Composite Parent)")
        print("- 다른 드라이버(FTDI VCP)가 그대로면 pyftdi에서 접근 불가")
        print("- 배선: CS/MOSI/MISO/SCLK 및 GND 공통, 전압 호환")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
