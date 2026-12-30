# Mẫu Cây Thư Mục Chuẩn Cho Unity (`Assets/_Project/`)

Tài liệu tra cứu cho [Rule 2: Chọn Kiến Trúc & Thiết Kế Cây Thư Mục](../rules/02-select-folder-architecture.md). Toàn bộ tài sản nội bộ và khu vực gói bên thứ ba (`ThirdPartyPackages/`) được gom gọn trong `Assets/_Project/` để luôn ghim lên đầu Project Window (vẫn giữ nguyên Unity Special Folder `Assets/Plugins/` ở gốc `Assets/` cho native DLL).

---

## 1. Preset A: `Type-Based` (Dự Án Nhỏ / Vừa, Game Jam, Solo, Team 1–3 Người)

Phân nhóm theo định dạng/loại tài sản; phù hợp khi số lượng tính năng chưa quá lớn và ưu tiên tốc độ tìm kiếm trực quan.

### 1.1. Biến thể 3D (Mặc định cho dự án 3D)
```text
Assets/
└── _Project/
    ├── Art/
    │   ├── Animations/
    │   ├── Fonts/
    │   ├── Materials/
    │   ├── Models/
    │   ├── Shaders/
    │   ├── Textures/
    │   └── VFX/
    ├── Audio/
    │   ├── Music/
    │   └── SFX/
    ├── Prefabs/
    │   ├── Characters/
    │   ├── Environment/
    │   └── UI/
    ├── Scenes/
    ├── ScriptableObjects/
    ├── Scripts/
    │   ├── Editor/
    │   └── Runtime/
    ├── Settings/
    └── ThirdPartyPackages/     # Gói bên thứ ba tách riêng trong _Project
```

### 1.2. Biến thể 2D (Lược bỏ nhánh 3D không dùng)
```text
Assets/
└── _Project/
    ├── Art/
    │   ├── Animations/
    │   ├── Fonts/
    │   ├── Materials/
    │   ├── Shaders/
    │   ├── Sprites/
    │   ├── Tilemaps/
    │   └── VFX/
    ├── Audio/
    │   ├── Music/
    │   └── SFX/
    ├── Prefabs/
    │   ├── Characters/
    │   ├── Environment/
    │   └── UI/
    ├── Scenes/
    ├── ScriptableObjects/
    ├── Scripts/
    │   ├── Editor/
    │   └── Runtime/
    ├── Settings/
    └── ThirdPartyPackages/     # Gói bên thứ ba tách riêng trong _Project
```

---

## 2. Preset B: `Hybrid / Feature-Based` (Dự Án Vừa–Lớn, Nhiều Thành Viên, Định Hướng `.asmdef`)

Kết hợp tầng dùng chung (`Core/` và `Shared/`) ở cấp dự án với các lát cắt dọc theo từng tính năng (`Features/<FeatureName>/`). Bên trong mỗi Feature dùng lại cấu trúc Type-Based thu gọn để dễ quản lý và sẵn sàng gắn Assembly Definition (`.asmdef`) theo từng module.

```text
Assets/
└── _Project/
    ├── Core/
    │   ├── Audio/
    │   ├── Input/
    │   ├── SaveSystem/
    │   └── Scripts/
    │       ├── Editor/
    │       └── Runtime/
    ├── Features/
    │   └── <FeatureName>/          # Ví dụ: Player, Combat, Inventory, Dialogue
    │       ├── Art/
    │       ├── Audio/
    │       ├── Data/               # ScriptableObjects riêng của tính năng
    │       ├── Prefabs/
    │       └── Scripts/
    │           ├── Editor/         # Tùy chọn nếu feature có tool Editor riêng
    │           └── Runtime/
    ├── Scenes/
    │   ├── Bootstrap/
    │   ├── Gameplay/
    │   └── UI/
    ├── Settings/
    │   ├── Input/
    │   └── Rendering/              # URP / HDRP Pipeline Assets & Volume Profiles
    ├── Shared/
    │   ├── Art/
    │   │   ├── Fonts/
    │   │   ├── Materials/
    │   │   ├── Shaders/
    │   │   └── UI/
    │   ├── Prefabs/
    │   └── Scripts/
    └── ThirdPartyPackages/         # Gói bên thứ ba tách riêng trong _Project
```

---

## 3. Preset C: `Feature Module` (Thêm Nhanh 1 Tính Năng Mới Vào Dự Án Đã Có)

Áp dụng khi chạy chế độ `SCAFFOLD_MODULE` trên dự án `Hybrid / Feature-Based`:

```text
Assets/_Project/Features/<FeatureName>/
├── Art/
├── Audio/
├── Data/
├── Prefabs/
└── Scripts/
    ├── Editor/                 # Chỉ tạo khi feature có inspector/tool Editor riêng
    └── Runtime/
```

*(Nếu dự án hiện tại đang tổ chức theo `Type-Based`, thêm nhánh `<FeatureName>/` đồng bộ vào các thư mục liên quan sẵn có như `Scripts/Runtime/<FeatureName>/`, `Prefabs/<FeatureName>/`, `ScriptableObjects/<FeatureName>/` thay vì tạo nhánh `Features/` lạc chuẩn.)*

---

## 4. Bảng Quy Chiếu Nhanh Vị Trí Đặt Tài Sản Unity

| Loại tài sản / Đuôi tệp | Vị trí ở `Type-Based` | Vị trí ở `Hybrid / Feature-Based` |
| :--- | :--- | :--- |
| C# Gameplay / MonoBehaviour (`.cs`) | `_Project/Scripts/Runtime/` | `_Project/Features/<Name>/Scripts/Runtime/` hoặc `_Project/Core/Scripts/Runtime/` |
| C# Custom Inspector / MenuItem (`.cs`) | `_Project/Scripts/Editor/` | `_Project/Features/<Name>/Scripts/Editor/` hoặc `_Project/Core/Scripts/Editor/` |
| Prefab (`.prefab`) | `_Project/Prefabs/` | `_Project/Features/<Name>/Prefabs/` hoặc `_Project/Shared/Prefabs/` |
| Scene (`.unity`) | `_Project/Scenes/` | `_Project/Scenes/` |
| ScriptableObject (`.asset`) | `_Project/ScriptableObjects/` | `_Project/Features/<Name>/Data/` |
| Input Actions (`.inputactions`), URP/HDRP Asset | `_Project/Settings/` | `_Project/Settings/Input/` hoặc `_Project/Settings/Rendering/` |
| Audio Mixer (`.mixer`), BGM, SFX | `_Project/Audio/` | `_Project/Core/Audio/` hoặc `_Project/Features/<Name>/Audio/` |
| Material, Shader, Texture, Sprite, Model | `_Project/Art/...` | `_Project/Features/<Name>/Art/` hoặc `_Project/Shared/Art/...` |
| Gói bên thứ ba / Asset Store tách riêng | `_Project/ThirdPartyPackages/` | `_Project/ThirdPartyPackages/` |
| Native DLL / Plugin biên dịch pha đầu | `Assets/Plugins/` (Special Folder gốc) | `Assets/Plugins/` (Special Folder gốc) |
