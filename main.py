from flatten_utils import normalize_sources,detect_root_file,topological_order_dfs,flatten_sources, norm_path
from etherscan_utils import fetch_bytecode, read_addresses, etherscan_get_source
from proxy_utils import detect_proxy
from scanner import scan_contracts
import sys
import os
def main():
    while True:  # vòng lặp menu
        print("\nSelect mode:")
        print("1. Scan DApp URL to find contracts")
        print("2. Input contract addresses manually / from JSON file")
        print("0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "0":
            break  # thoát chương trình
        elif choice == "1":
            url = input("Enter DApp URL: ").strip()
            contracts = scan_contracts(url)
            addresses = list(contracts)
            print("\nFound contracts:")
            for i, addr in enumerate(addresses, 1):
                print(f"{i}. {addr}")

            run_now = input("Run flatten & check proxy for these contracts now? (y/n): ").strip().lower()
            if run_now != 'y':
                continue  # quay lại menu chính
        elif choice == "2":
            addresses = read_addresses()
            if not addresses:
                print("No addresses provided.")
                continue
        else:
            print("Invalid choice.")
            continue
    # Xử lý từng address: flatten + check proxy
        for address in addresses:
            print(f"\n[i] Processing {address}")
            try:
                # 1️⃣ Check proxy
                proxy_type, impl = detect_proxy(address)
                if proxy_type and impl:
                    print(f"[Proxy] {proxy_type} → {impl}")
                    address_to_use = impl
                else:
                    print("[Proxy] Not a proxy or cannot detect")
                    address_to_use = address

                # 2️⃣ Try to get verified source
                try:
                    row = etherscan_get_source(address_to_use)
                    files = normalize_sources(row)
                    files = {norm_path(k): v for k, v in files.items()}
                    preferred = row.get("ContractName") or None
                    root = detect_root_file(files, preferred_contract_name=preferred)
                    order, unresolved_imports = topological_order_dfs(files, root)
                    flattened = flatten_sources(files, order, unresolved_imports=unresolved_imports)
                    out_path = os.path.join("contracts", f"flatten_{address_to_use}.sol")
                    with open(out_path, "w", encoding="utf-8") as f:
                        f.write(flattened)
                    print(f"[OK] Verified contract source written to {out_path}")
                except Exception as e:
                    # Nếu không verified → lấy bytecode
                    print(f"[INFO] Contract not verified or error: {e}")
                    bytecode = fetch_bytecode(address_to_use)
                    if bytecode:
                        os.makedirs("bytecode", exist_ok=True)
                        out_path = os.path.join("bytecode", f"bytecode_{address_to_use}.bin")
                        with open(out_path, "w") as f:
                            f.write(bytecode)
                        print(f"[OK] Bytecode written to {out_path}")
                    else:
                        print(f"[ERROR] Cannot fetch bytecode for {address_to_use}")
            except Exception as e:
                print(f"[ERROR] {address}: {e}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)