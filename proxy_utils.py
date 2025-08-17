from web3 import Web3
from setting import IMPLEMENTATION_SLOT, BEACON_SLOT, ZEPPELINOS_SLOT,w3
def detect_proxy(address):
    """
    Phát hiện proxy type + lấy implementation address nếu có.
    Args:
        address (str): Proxy contract address
    Returns:
        tuple(str, str): (proxy_type, implementation_address) hoặc (None, None)
    """
    address = Web3.to_checksum_address(address)
    print(f"[🔍] Kiểm tra proxy cho contract address: {address}")
    slots = {
        "EIP-1967 Implementation": IMPLEMENTATION_SLOT,
        "EIP-1967 Beacon": BEACON_SLOT,
        "ZeppelinOS Implementation": ZEPPELINOS_SLOT
    }

    # 1️⃣ Kiểm tra các loại proxy dựa trên storage slot
    for name, slot in slots.items():
        impl_addr = get_implement_address(address, slot)
        if impl_addr:
            print(f"✅ {name}: {impl_addr}")
            return name, impl_addr

    # 2️⃣ Kiểm tra Minimal Proxy (EIP-1167)
    bytecode = w3.eth.get_code(address).hex()
    if (
        bytecode.startswith("0x363d3d373d3d3d363d73") and
        bytecode.endswith("5af43d82803e903d91602b57fd5bf3")
    ):
        # Lấy 20 byte địa chỉ implementation từ giữa bytecode
        possible_impl = "0x" + bytecode[-46:-6]
        if Web3.is_address(possible_impl):
            possible_impl = Web3.to_checksum_address(possible_impl)
            print(f"[✅] Minimal Proxy (EIP-1167) → Implementation: {possible_impl}")
            return "Minimal Proxy (EIP-1167)", possible_impl
        else:
            print("[⚠️] Minimal Proxy phát hiện nhưng không trích xuất được implementation")
            return "Minimal Proxy (EIP-1167)", None

    print("[❌] Không phát hiện proxy")
    return None, None
def get_implement_address(address, slot):
    """
    Lấy địa chỉ implementation contract từ một proxy contract
    dựa vào storage slot.
    Args:
        address (str): Địa chỉ proxy contract (0x...)
        slot (str): Storage slot dạng hex (ví dụ slot của EIP-1967 implementation)

    Returns:
        str: Địa chỉ implementation (0x...) nếu tìm được, None nếu không.
    """
    raw = w3.eth.get_storage_at(address, slot)  # Lấy dữ liệu 32 byte tại slot
    if raw and int.from_bytes(raw, 'big') != 0:  # Kiểm tra slot có dữ liệu
        # Lấy 20 byte cuối (địa chỉ Ethereum) và convert thành 0x...
        return Web3.to_checksum_address("0x" + raw[-20:].hex())
    return None