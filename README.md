<div align="center">

# Wild Kernels (Personal AI-Modded Fork) — 6.1 LTS
**Mi 14 Ultra Edition**

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Third-Party Notices](https://img.shields.io/badge/notices-THIRD__PARTY_NOTICES-lightgrey.svg)](THIRD_PARTY_NOTICES.md)

</div>

> [!CAUTION]
> **DISCLAIMER / ОТКАЗ ОТ ОТВЕТСТВЕННОСТИ**
> **RU:** Личный архив экспериментов. Модифицировано с помощью ИИ (Qwen, GLM) исключительно для моего устройства. Я не разработчик проекта, не даю поддержки и не исправляю ошибки. Прошивка — на ваш страх и риск.
> **EN:** Personal experiment archive. AI-modded (Qwen, GLM) exclusively for my device. I am not the project developer, I provide no support or bug fixes. Flash at your own risk.

---

## 📌 About / О проекте

**RU:** Персональный форк [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS).
- **Цель:** Android GKI 2.0 (**Kernel 6.1 LTS only**).
- **Устройство:** Оптимизировано для **Mi 14 Ultra**.
- **Эксперимент:** Ветка `prism-nms` — это исследование возможностей ИИ, ведется чисто для себя. На данный момент работает стабильно.
- **Workflow:** В воркфлоу доступны и другие ядра/рут-флаворы, но их работоспособность не проверялась. Мой фокус — исключительно связка с **KernelSU-Next**.

**EN:** Personalized fork of [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS).
- **Target:** Android GKI 2.0 (**Kernel 6.1 LTS only**).
- **Device:** Optimized for **Mi 14 Ultra**.
- **Experiment:** The `prism-nms` branch is an AI-assisted experiment developed for personal use. Currently stable on my device.
- **Workflow:** Other kernels and root flavors are available in the workflow, but their functionality is not guaranteed. My focus is exclusively on the combination with **KernelSU-Next**.

---

## 🚀 Features / Особенности

- **Root:** KernelSU-Next
- **Hiding:** SUSFS (Ptrace Leak Fix, Unicode Fix)
- **Modules:** NoMount / Mountify (mount metamodules)
- **Security:** Baseband Guard (partition protection)
- **Network:** WireGuard, BBR, IPSet, CIFS
- **System:** TMPFS (xattr / POSIX ACLs), BPF (BTF / eBPF / FUSE-BPF)
- **Performance:** NTSync, DroidSpaces
- **Custom Mods:**
    - Prism (VFS driver) `[prism-nms branch]` **(mod)**
    - NMS (NoMount-Suite) `[prism-nms branch]` **(mod)**
    - ZRAMWB (ZRAM WriteBack) **(mod)**
    - BBRv3 (Network optimization) **(mod)**

> [!TIP]
> **Wiki:** [Original Documentation](https://github.com/WildKernels/GKI_KernelSU_SUSFS/wiki)
> *(RU: Только для основной ветки оригинала, может быть неактуальна для этого форка / EN: For original main branch only, may be outdated for this fork)*

---

## ❤️ Special Thanks / Благодарности

**Core projects:** KernelSU-Next (rifsxd), SUSFS (simonpunk), NoMount (maxsteeel), DroidSpaces (ravindu644), BBG (vc-teahouse), AnyKernel3 (osm0sis), Sultan Kernels (kerneltoast).

---

## 🛠 Support & Donations / Поддержка и Донаты

**RU:** Я не оказываю поддержку. По всем вопросам, стабильным сборкам и разработке обращайтесь к **оригинальному автору**.
**EN:** I provide no support. For technical help, stable builds, and main development, please contact the **original author**.

**Main Repo:** [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS)

<div align="center">

[![Telegram Group](https://img.shields.io/badge/Telegram-%40WildKernelsTG-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/WildKernelsTG)
[![Telegram DM](https://img.shields.io/badge/Telegram-%40TheWildJames-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/TheWildJames)

</div>

**Support Original Author / Поддержать автора:**
- PayPal: `bauhd@outlook.com` | Card: [Stripe](https://buy.stripe.com/5kQ28sdi08Nr0Xc2fU5os00)
- LTC: `MVaN1ToSuks2cdK9mB3M8EHCfzQSyEMf6h`
- BTC: `3BBXAMS4ZuCZwfbTXxWGczxHF4isymeyxG`
- ETH: `0x2b9C846c84d58717e784458406235C09a834274e`
- Patreon: [WildKernels](https://patreon.com/WildKernels)
