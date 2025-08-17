# Smart Contract Scanner & Flattener

## 📌 Giới thiệu

Tool này giúp **tìm, phân tích và xử lý smart contract** từ một DApp
hoặc từ địa chỉ contract đã biết.\
Các chức năng chính: 1. **Quét DApp URL** → Tìm tất cả địa chỉ smart
contract xuất hiện trong HTML/JS/API response.\
2. **Kiểm tra Proxy Contract** → Hỗ trợ EIP-1967, Beacon, ZeppelinOS,
Minimal Proxy (EIP-1167).\
3. **Tải Source Code từ Etherscan** (nếu contract đã verified).\
4. **Flatten Contract** → Ghép toàn bộ file Solidity thành một file duy
nhất để phân tích bằng Slither/Mythril.\
5. **Fallback sang Bytecode** nếu contract chưa verified.

------------------------------------------------------------------------

## 📂 Cấu trúc thư mục

    contracts_found.json   # JSON chứa danh sách contract tìm được
    etherscan_utils.py     # Hàm lấy bytecode/source code từ Etherscan
    flatten_utils.py       # Hàm flatten Solidity sources
    main.py                # Entry point (menu CLI)
    proxy_utils.py         # Phát hiện proxy & implementation
    scanner.py             # Quét website để tìm smart contract
    setting.py             # Cấu hình API, Infura, regex

------------------------------------------------------------------------

## ⚙️ Cài đặt

### 1. Clone repo & cài dependencies

``` bash
git clone <repo_url>
cd <repo_folder>
pip install -r requirements.txt
```

Yêu cầu chính: - `web3` - `requests` - `playwright` - `beautifulsoup4`

Chạy thêm:

``` bash
playwright install
```

### 2. Cấu hình API

Mở `setting.py` và chỉnh: - `ETHERSCAN_API_KEY` → API key của Etherscan
(Sepolia hoặc mainnet tùy mục tiêu).\
- `INFURA_URL` → URL RPC từ Infura (hoặc Alchemy).

------------------------------------------------------------------------

## 🚀 Sử dụng

Chạy chương trình:

``` bash
python main.py
```

Bạn sẽ thấy menu:

    Select mode:
    1. Scan DApp URL to find contracts
    2. Input contract addresses manually / from JSON file
    0. Exit

### Mode 1: Quét DApp URL

-   Nhập URL DApp (VD: `https://app.uniswap.org`).\
-   Tool sẽ:
    -   Phân tích HTML/JS → tìm địa chỉ `0x...`.\
    -   Dùng **Playwright** bắt request API → tìm thêm contract.\
    -   Kiểm tra qua RPC để xác định có phải smart contract hay không.\
    -   Lưu vào `contracts_found.json`.

### Mode 2: Nhập contract address

-   Có thể nhập **1 địa chỉ** hoặc **JSON file chứa nhiều địa chỉ**.\
-   Ví dụ JSON (`contracts.json`):

``` json
[
  "0x1234abcd5678ef901234567890abcdef12345678",
  "0xabcdabcdabcdabcdabcdabcdabcdabcdabcdabcd"
]
```

------------------------------------------------------------------------

## 📥 Output

-   Nếu contract **verified** → tạo file flatten tại:

        contracts/flatten_<address>.sol

-   Nếu contract **chưa verified** → lưu bytecode tại:

        bytecode/bytecode_<address>.bin

------------------------------------------------------------------------

## 🛠️ Use Case

-   Chuẩn bị source để phân tích bằng **Slither, Mythril,
    SmartBugs...**\
-   Tự động phát hiện proxy & lấy implementation gốc.\
-   Thu thập contract trong DApp để pentest hoặc audit.
