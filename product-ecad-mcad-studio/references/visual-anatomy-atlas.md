# 8-Domain Electronic & Mechanical Visual Anatomy Atlas (v1.2.0)

Distilled from **52 high-resolution visual inspections** across **OSHWHub (立创开源硬件平台)** real PCBA photos + engineering design drawings and **Wikimedia Commons** open-license studio macros. All 38 curated visual references are bundled locally inside `assets/reference_gallery/` (indexed by `assets/reference_gallery/gallery_index.json`), paired with 6 Cortico-format `<=350`-token Experience Cards in `assets/experience_cards/`.

> **Mandatory Workflow Rule**: Before modeling any component family below, load the matching `assets/experience_cards/<card>.md` and inspect the linked local photo(s) in `assets/reference_gallery/` (`read_file`) so exact chamfers, lead bends, solder fillets, wall thickness, and material contrasts match real hardware.

---

## 1. Electronic Components (电子元器件 — 13 Sub-Families)

| Sub-Family | Covered Parts | Critical Visual & 3D Geometry Cues | Local Gallery Reference |
|---|---|---|---|
| **Resistors (电阻器)** | 固定电阻 (0402–2512/色环插件)、可变电阻、多圈电位器、NTC/PTC 热敏电阻、MOV 压敏电阻、光敏电阻、排阻、电阻网络 | SMD 厚膜电阻：哑光黑釉面印白码 (`103`/`R002`) + 苍白陶瓷侧底 + U 形银端帽与凹面焊锡弯月面；多圈电位器：U 形拉丝金属罩+钴蓝内框+一字黄铜调阻螺杆；MOV：高光蓝环氧圆饼+引脚本体 2–3 mm 泪滴裙边；光敏电阻：顶面蛇形硫化镉橙红曲线+透明环氧覆膜；排阻：多端齿状侧电极 (`4P8R`) 或 SIP 单列扁排。 | `01_components/potentiometer_multiturn_trimit.jpg`<br>`01_components/varistor_mov_disc.jpg`<br>`01_components/oshw_relay_optocoupler_tht_board.jpg` |
| **Capacitors (电容器)** | 陶瓷 MLCC、铝电解 (贴片 V-chip / 直插 / 牛角)、钽电容、薄膜 MKP/轴向电容、超级电容、可变电容 | MLCC：浅褐高光陶瓷体 (`R=0.22`) + 亮银三层包端电极 + 凹面锡角；贴片 V-chip 电解：铝筒压入倒角黑塑方座(倒角=正极)+顶半圆黑极性标；直插电解：亮面 PVC 缩套卷边+底部压痕沟+铝顶 K/十字防爆槽；钽电容：斜边黑/黄环氧+阳极条+底折 J 脚；薄膜电容：圆角黄/蓝/黑方盒或轴向黑卷筒+内凹颗粒灌封底；超级电容：大直径双极铝筒/模组；可变电容：半圆交错定动金属片+旋调十字槽。 | `01_components/capacitors_multi_family_lineup.jpg`<br>`01_components/capacitor_axial_film.jpg`<br>`01_components/oshw_supercap_power_inductor_pcba.jpg` |
| **Inductors (电感器)** | 固定/一体成型功率电感、可变电感、线圈、磁珠、开关变压器 | 一体成型电感：圆角深灰铁粉芯方体 (`150`/`100`) + 底部折弯宽银焊端；绕线共模/色环电感：磁环/工字芯 + 可见漆包铜绕组；磁珠：深灰近黑陶瓷体+银端帽；高频变压器：EE/PQ 铁氧体芯+亮黄聚酰亚胺胶带包覆+底部多针骨架；扁铜立绕线圈：矩形截面扁铜线螺旋+耐高温 PBT 支架+径向铁氧体磁条。 | `01_components/oshw_supercap_power_inductor_pcba.jpg`<br>`02_pcb_interconnects/oshw_gan65w_multiboard_slot_pcba.jpg` |
| **Crystals & Oscillators (晶体与振荡器)** | 石英晶体谐振器 (3225/HC-49US)、陶瓷谐振器、有源振荡器 | SMD 3225/5032 四焊盘晶振：米棕陶瓷基座 + 阶梯式激光封焊倒角金属顶盖 + 金色转角凹槽焊端；HC-49US：跑道形冲压不锈钢壳+底绝缘垫+鸥翼弯脚；陶瓷谐振器：蓝/橙环氧3脚小扁块。 | `02_pcb_interconnects/oshw_black_enig_usbhub_pcba.jpg` |
| **Diodes (二极管)** | 整流、肖特基、稳压、LED、光电、变容二极管 | SMA/SMB/SOD-123：黑环氧体 + 明显银白阴极条 + J/扁折翼脚；轴向 DO-41：黑圆柱+银灰阴极环+90°弯脚；直插 LED：透明/雾面穹顶柱+底部法兰缺口(负极)；SMD LED：白塑杯反射碗+透明黄荧光硅胶；光电二极管：玻璃半球管或 TO-5 带玻璃窗金属壳露出蓝黑硅片。 | `01_components/diodes_photodiodes_packages.jpg`<br>`01_components/oshw_relay_optocoupler_tht_board.jpg` |
| **Transistors (晶体管)** | BJT、MOSFET、JFET、IGBT、晶闸管 | SOT-23：2.9×1.3 mm 微拔模黑体+一侧2脚对侧1脚鸥翼；TO-92：D 形柱+外扩15°三脚；TO-220/247：顶带真圆孔金属背板(或全塑封沉孔)+侧面锁扣槽+上宽下窄 2:1 台阶脚；TOLL/D2PAK/DFN5×6：低矮大散热底面，多颗需等高成排共压散热条。 | `01_components/power_semiconductors_to220_to247.jpg`<br>`01_components/transistors_sot23_to92_to126.jpg`<br>`02_pcb_interconnects/oshw_esc100v_copper_busbar_pcba.jpg` |
| **Optoelectronics (光电器件)** | 光电耦合器、激光二极管、红外发射/接收管 | 光耦 (PC817/EL817)：黑/白 DIP-4 或 SOP-4 跨越 PCB 隔离铣槽；激光二极管：两段车削黄铜圆筒(微刀纹)+前端准直镜孔+热缩尾套；红外接收头：金属屏蔽罩窗格包覆黑球面透镜体+3直插脚。 | `01_components/opto_laser_diode_brass.jpg`<br>`01_components/oshw_relay_optocoupler_tht_board.jpg`<br>`02_pcb_interconnects/oshw_gan65w_multiboard_slot_pcba.jpg` |
| **ICs (集成电路)** | CPU/GPU/MCU/FPGA、逻辑、RAM/ROM/Flash、运放/比较器、ADC/DAC、PMIC、时钟、RF、接口、驱动芯片 | TQFP/LQFP/SOIC：微磨砂哑光碳黑环氧 (`R=0.55`)、45°角微倒角、左下 Pin-1 凹圆坑+浅灰激光字、三段鸥翼脚贴铜盘形成亮银弯月面；QFN/DFN：四边可见侧面可润湿半镀锡焊端；BGA/CPU/GPU：绿色/蓝色有机基板(Interposer) + 顶部抛光金属 IHS 均热盖或裸露镜面蓝灰硅片(Die)；LGA 插座配冲压钢 ILM 压框与弹力压杆。 | `01_components/ic_tqfp100_mcu_solder_macro.jpg`<br>`02_pcb_interconnects/oshw_lga1700_motherboard_full.jpg`<br>`01_components/oshw_supercap_power_inductor_pcba.jpg` |
| **Switches & Relays (开关与继电器)** | 轻触开关、按钮、微动、限位、电磁继电器、固态继电器、断路器 | SMD 轻触开关：黑塑底+4角热熔柱+45°倒角镀镍钢框+卷边圆孔+内凹圆帽+4鸥翼脚；微动开关：长方黑壳+不锈钢长压臂/滚轮+3快插片；电磁继电器：亮蓝/黑塑方壳 (`SRD-05VDC`)；固态继电器：浅灰玻纤阶梯壳+底铝板+顶部圆柱螺丝刀通孔直达内部镀锌压线框。 | `01_components/switch_smd_tactile_macro.jpg`<br>`01_components/relay_solid_state_ssr.png`<br>`01_components/oshw_relay_optocoupler_tht_board.jpg` |
| **Connectors (连接器)** | 板对板 B2B、USB、Type-C、FFC/FPC、插座、端子、线束、IC 插座 | Type-C/USB：冲压拉丝不锈钢壳+燕尾拼缝+喇叭入口+顶部弹片凹点+内黑/橙舌片与金触点+长圆槽插板耳；FPC ZIF：低矮白/黑塑框+棕色/黑色翻转压盖+密排镀金脚；JST/XT30/KF301：防呆镂空尼龙罩露可见方形金属针或黄铜升压夹与十字螺钉；2.54 mm 排针：倒角镀金方针+凹槽黑胶座。 | `01_components/connector_micro_usb_shell_pins.jpg`<br>`02_pcb_interconnects/oshw_black_enig_usbhub_pcba.jpg`<br>`07_oshwhub_design_drawings/oshw_pcb_typec_power_routing_detail.jpg` |
| **Sensors (传感器)** | 加速度计、陀螺仪、温湿度、气压、图像、指纹、霍尔、环境光、接近传感器 | MEMS IMU/气压计：金属盖或 LGA 微小陶瓷方盒(气压计顶开精密微圆气孔)；温湿度模块 (DHT11/SHT)：外置蓝/白网格透风塑料笼避免机内自发热；CMOS 图像传感器：陶瓷 LCC 底座+玻璃封窗+虹彩微透镜硅阵；指纹模组：金属不锈钢感应环+哑光黑/同色蓝宝石镀膜盖板。 | `05_thermal_fans_meshes/oshw_3dprint_fan_grille_oled_dht11.jpg`<br>`06_imaging_wireless/camera_multi_lens_periscope_array.jpg` |
| **Audio & Vibration (音频与振动)** | 扬声器、麦克风、MEMS 麦、蜂鸣器、振动马达 | 蜂鸣器：圆柱黑壳顶开真实出声圆孔露出内部黄铜振片；MEMS 麦克风：金属屏蔽小方盒+顶/底圆形拾音气孔+外围镀金接地环；扬声器/音腔：注塑密封黑音腔箱+弹性金属接触弹片+网格透声窗；转子/扁平/线性马达：扁平硬币不锈钢壳(ERM)或矩形长方不锈钢壳(LRA)引出双细线或 FPC 焊盘。 | `01_components/oshw_relay_optocoupler_tht_board.jpg` |
| **Protection (保护元件)** | 保险丝、自恢复 PTC、TVS、ESD 器件 | 玻璃/陶瓷管保险丝：透明玻璃或白陶瓷筒+两端镀镍金属帽+黄铜弹夹；PTC 自恢复：亮橘环氧圆饼/方片+双脚 Ω 形支撑弯；TVS/ESD：SMA/SOD-323/DFN-1006 贴紧 USB-C 接口差分线入口放置。 | `01_components/protection_ptc_polyfuse.jpg`<br>`02_pcb_interconnects/oshw_gan65w_multiboard_slot_pcba.jpg` |

---

## 2. PCB & Interconnects (电路板与互连)
- **PCB / 刚柔结合板 / 载板**：绿/黑/紫阻焊层半光泽 (`R=0.32–0.38`) 下需保留铜箔走线微凸起伏与过孔阵列；大电流焊盘使用**棋盘格阻焊坝 (window-pane soldermask)** 防连锡偏流，或直接回流焊实心裸铜排；高压强弱电间铣出空气隔离槽；四角安装孔配沉金 8 过孔接地皇冠环。
- **FPC / 排线 / 跳线**：0.1–0.2 mm 半透明金琥珀色聚酰亚胺 (Kapton) 薄膜透出深铜平行细线，端头配刚性 PI/FR-4 补强片与镀金金手指。
- **屏蔽罩 (RF EMI Shield Can)**：冲压哑光洋白铜/镀镍钢折边方罩，四角冲切折弯释放槽，顶面带规律圆形散热/回流焊透气孔阵，卡扣于 PCB 周边金属围框。
- **焊锡 / 锡膏 / 导电导热绝缘胶 / 天线与接地弹片**：焊点呈亮银凹面弯月形 (`M=0.95, R=0.14`)；天线/接地弹片为弯曲 C 形或悬臂形镀金铍铜微冲压片。
- **Gallery**: `02_pcb_interconnects/{fpc_polyimide_ribbon,oshw_black_enig_usbhub_pcba,oshw_gan65w_multiboard_slot_pcba,oshw_esc100v_copper_busbar_pcba,oshw_lga1700_motherboard_full}.jpg`

## 3. Display & Interaction (显示与交互)
- **LCD / OLED / AMOLED / Mini-LED / 盖板玻璃**：量产级外观须将显示模组内嵌于 1.5–2.0 mm 倒角边框或平齐暗边盖板玻璃下（隐藏安装螺钉），边缘带微倒角高光；DIY 原型可露出蓝色 0.96" OLED 模块 PCB 与顶部 4-pin 排针。
- **按键 / 滚花旋钮 / 键盘 / 卡托**：金属编码器旋钮需做圆周滚花纹 + 前端 45° 亮倒角；卡托为精铣枪灰金属框带 0.3 mm 沉台、45° 防呆斜角与外环哑光橡胶防水 O 型圈。
- **Gallery**: `03_display_interaction/{sim_microsd_tray_oring,oshw_140w_tft_display_charger,oshw_handheld_clamshell_screen}.jpg`

## 4. Structural & Mechanical Parts (结构件)
- **挤压铝壳 / 注塑对合壳 / 中框 / 支架**：挤压铝壳具备 1.5–2.0 mm 真实壁厚、外侧多条纵向细槽（隐藏中线分型缝并形成各向异性拉丝感）、内壁一体拉出 **1.8–2.0 mm PCB 导向滑槽**（架高主板 3–4 mm 防插件脚碰壳短路）、底部加强筋与四角 C 形螺纹槽；端盖采用喷砂阳极平铝板配齐平沉头十字螺钉；标准 USB-A 开孔 `13.0 × 6.1 mm`（单边间隙 `0.25–0.5 mm`），接口金属边内缩 `0.5–1.0 mm`。
- **紧固件与辅材**：沉头/盘头螺钉严格齐平或贴面不悬空；六角黄铜隔离柱、卡扣、金属转轴/铰链（多片摩擦阻尼片+D轴）、钕铁硼镀镍磁铁、O 型密封圈、泡棉、高温胶带、激光铭牌。
- **Gallery**: `04_structural_enclosures/*` + `07_oshwhub_design_drawings/oshw_cad_*.jpg`

## 5. Power & Thermal Management (能源与散热)
- **电池 / 电芯 / BMS**：铝塑膜软包锂电（银灰密封热压折边 + 前端黄色高温胶带包覆保护板 + 镍片焊点）或 18650 圆柱电芯包 + 镍带点焊 + BMS 平衡板。
- **散热片 / 热管 / 均热板 / 散热风扇 / 导热垫**：
  - **挤出/CNC 散热片**：底板 + 平行薄鳍片（厚 1.2–1.8 mm，节距 3.5–4.5 mm，前端 45° 倒角与 CNC 避让槽）。
  - **热管 & 均热板 (VC)**：弯曲拉制光滑铜管 (`Ø4–8 mm`, `R=0.22`) 压入铝底座半圆槽，穿入密集 0.3–0.4 mm 冲压扣 Fin 鳍片栈；均热板为薄型冲压紫铜密封腔带抽真空封尾折耳。
  - **轴流风扇**：倒角方框 + 4 角安装加强筋 + 圆喇叭进风口 + 4 根弧形导流支撑筋 + 阶梯轮毂 + **多截面放样、带拱度与轮毂到叶尖扭转角的真机翼叶片**。
  - **离心鼓风机**：40–50 片极薄 (~0.4 mm) 前弯弧形叶轮 + 渐扩阿基米德螺旋蜗壳 + 薄金属盖板。
- **Gallery**: `05_thermal_fans_meshes/*`

## 6. Imaging & Wireless (成像与无线)
- **摄像头模组 / 镜头 / VCM**：独立 PVD 金属微倒角装饰环 + 多层同心阶梯哑光黑消光镜筒 + 凸面 AR 增透镀膜镜片（青蓝/品红反光）；潜望长焦呈现 2:3 圆角矩形棱镜窗；内部音圈马达为正方形金属屏蔽罩包裹多片非球面镜组与金色 FPC 排线。
- **天线与无线线圈**：PCB 蛇形倒 F 沉金天线（禁铺铜净空区）；Qi 无线充电线圈为多股利兹漆包铜线扁平阿基米德螺旋粘附于深灰柔性铁氧体隔磁片上；NFC 天线为柔性聚酰亚胺上印刷的多匝矩形扁平铜环。
- **Gallery**: `06_imaging_wireless/camera_multi_lens_periscope_array.jpg`

## 7. Other Functional Parts (其他功能件：网罩、声学、马达与包装)
- **网状结构与防护网罩（严禁贴假贴图，必须建真通孔实体！）**：
  1. **同心圆防护网罩**：圆角方框 + 实心中心圆牌 + 4–6 圈同心圆环 + 4–8 根径向加强辐条 + 卡扣/螺钉安装耳。
  2. **六边形蜂窝网罩 (Honeycomb)**：规则六边形通孔阵与等厚金属/塑胶筋网，带真实穿孔壁厚。
  3. **斜百叶风道格栅 (Louver)**：外框内嵌多片 30°–45° 倾斜导流叶片。
  4. **错排圆孔扬声器/防尘网 (Perforated Mesh)**：60° 错排密集圆孔冲孔板 + 细微反光边缘；防尘网与防水透气膜 (ePTFE) 呈超细微孔深灰哑光织物/微膜夹于双面背胶环内。
- **声学/马达/包装**：密闭注塑音腔、硅胶密封麦克风导音孔道、矩形线性马达 (LRA)、模塑纸浆/EPE 珍珠棉缓冲内衬与开槽瓦楞包装盒。
- **Gallery**: `05_thermal_fans_meshes/grille_axial_fan_concentric_guard.jpg`, `04_structural_enclosures/oshw_desktop_psu_knurled_louvers.jpg`, `03_display_interaction/oshw_140w_tft_display_charger.jpg`

## 8. OSHWHub Engineering Design Drawings Standards (立创开源设计图规范)
Bundled in `assets/reference_gallery/07_oshwhub_design_drawings/`:
1. **模块化原理图 (`oshw_schematic_usb2_hub_full.jpg`)**：按电源输入、主控核心、接口输出分框，确保 BOM 与 3D 元件 100% 对应无幻觉。
2. **尺寸标注 2D PCB (`oshw_pcb_layout_85x31_8mm_dims.jpg`)**：明确板框外尺、接口中心距、壳体滑槽边缘禁布带 (1.5–2.0 mm) 与差分对 GND 过孔墙。
3. **局部封装焊盘 (`oshw_pcb_typec_power_routing_detail.jpg`)**：USB-C/USB-A 固定耳用镀铜长圆槽，去耦电容紧贴引脚。
4. **3D 外壳 CAD 与公差表 (`oshw_cad_extruded_enclosure_3d.jpg`, `oshw_cad_cutout_clearance_params.jpg`)**：显式体现壁厚 (1.5–2.0 mm)、90° 沉孔锥面与 `0.25–0.5 mm/边` 工程开孔间隙。
