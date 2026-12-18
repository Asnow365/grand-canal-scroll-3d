# 京杭大运河全图

**中国古画三维长卷 · 卷八**　　[看《一水通京》MP4](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal.mp4)　·　[整卷三维模型 GLB](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal.glb)　·　[双向游览 HTML](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal.html)　·　[完整工程 ZIP](https://github.com/Asnow365/grand-canal-scroll-3d/archive/refs/heads/main.zip)

杭州拱宸桥下，一艘乌篷船从中孔穿过。抬头能看见桥上的行人。把视线越过两岸水阁，便能沿同一条水路北上，过江、过闸、过漕仓，一直走到北京。

[![杭州拱宸桥的三孔石拱、桥上行人与穿桥乌篷船](media/Gongchen.webp)](media/Gongchen.jpg)

**杭州 · 拱宸桥**　　[看两岸全景，13,440 × 3,696](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/media/Wharf.jpg)　·　[看船穿桥](media/Sampan.jpg)

## 一水通京

[40 秒展示片](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal.mp4)用十三个镜头，把运粮船的一程压进从晨光到月夜的一天。开头贴着船篷过桥，渡长江时把镜头拉远，清江浦一段让两侧闸墙逐渐占满画面。临清的仓门掠过后，通州塔影下只剩桨声和箫声。

| 片中时间 | 沿途所见 |
| --- | --- |
| 00–08 秒 | 杭州晨雾、拱宸桥、乌篷穿桥 |
| 08–14 秒 | 苏州水市与虎丘云岩寺塔 |
| 14–20 秒 | 镇江渡江，抵扬州东关古渡 |
| 20–26 秒 | 俯看清江浦双闸，再贴近闸口 |
| 26–32 秒 | 临清漕仓、装卸吊架与粮船 |
| 32–40 秒 | 通州燃灯塔，夕照转入月夜 |

画幅 1792 × 784，24 帧每秒，共 960 帧。H.264 视频与 48 kHz AAC 立体声。[配乐和环境声](src/music.py)由程序合成。下方每幅动图均可点开查看 2560 × 1120 静帧。

[![苏州的粉墙水阁、船埠和虎丘塔](media/Market.webp)](media/Market.jpg)

**苏州 · 水阁连市**　　[望虎丘](media/Tiger.jpg)　·　[沿岸远眺](media/Suzhou.jpg)

[![渡过长江，沿扬州东关城楼前的漕船回望](media/Yangzhou.webp)](media/Yangzhou.jpg)

**扬州 · 东关古渡**　　[长江帆影](media/Jiang.jpg)　·　[临水看楼](media/Pavilion.jpg)

[![清江浦闸墙和闸间的小船](media/Lock.webp)](media/Lock.jpg)

**淮安 · 清江浦双闸**　　[俯瞰闸区](media/Locks.jpg)　·　[闸口近景](media/Gate.jpg)　·　[南旺分水](media/Nanwang.jpg)

[![通州燃灯塔下灯火渐明，月色落在运河上](media/Moon.webp)](media/Moon.jpg)

**通州 · 月下燃灯塔**　　[临清漕仓](media/Grain.jpg)　·　[天津水岸](media/Tianjin.jpg)　·　[通州落日](media/Dusk.jpg)　·　[京师东门](media/Capital.jpg)

## 两种读图方向

[**横卷，57,600 × 1,920**](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal-Scroll.jpg) 取古图左北右南的方向，从右端杭州向左展卷。为把大幅转弯的河段纳入狭长画幅，横卷的投影跟随河道起伏。[**全境俯视图，4,896 × 9,312**](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal-Atlas.jpg) 则保留地形的平面方位，上北下南。

[![运河全卷缩览，左端北京，右端杭州](media/Scroll.jpg)](https://raw.githubusercontent.com/Asnow365/grand-canal-scroll-3d/main/Canal-Scroll.jpg)

取意国家测绘档案资料馆藏清代佚名[《京杭运河全图》](https://www.csgpc.org/detail/23394.html)。从公开的原图局部与著录中选取浅绿水面、棕线堤岸和黄河赭色。另用大都会艺术博物馆藏另一幅运河地图的[五段原图](reference/README.md)对照闸口、湖泊与城池。

地貌来自 Mapzen 高程，河湖参考 EC JRC/Google 卫星水面记录。以 [80 个经纬度控制点](src/places.tsv)连接江南运河、里运河、中运河、鲁运河、南运河、北运河和通惠河。狭窄与断流处按沿线走向补绘。主航道加宽，山体拔高，楼船与行人按微缩景观比例重绘。历史水位、旧河线和逐户位置无法由现代资料精确复原。[数据来源、方法和偏差](CREDITS.md)

## 在同一座模型里游览

整卷共用一张连续地形网格，场景中有 **19 座桥、两处双闸、42 处码头、171 艘船、446 组建筑和 2,306 株树**。598 位独立人物会在原地轻轻转身，舟船随波起伏，乌篷船往返于拱宸桥下。随船人物跟船运动，闸门保持开启。

- **游览**　用支持 WebGL 2 和 gzip 解压的新版浏览器打开独立的 `Canal.html`。模型、相机和光影数据已内嵌。点「北上入京」启程，单程五分钟。点「南归」从对岸返航。「全境」可点地名登船，横屏左北右南，竖屏上北下南。
- **展厅**　完整工程中的 `index.html` 汇集影片、长卷、动图与七处游览入口。点开横卷后滚动鼠标或横向滑动即可移步看景。
- **建模**　在 Blender 中导入 `Canal.glb`，将帧率设为 24，播放第 0 至 7200 帧，切到「沿河行舟」相机。模型只有一个场景，桥闸、房屋、人物与舟船可分别选取。GLB 保留基础色和动作，电影中的水面反光、雾色和灯影由渲染器计算。

| 操作 | 功能 |
| --- | --- |
| 空格 / M | 播放或暂停 / 切换北上与南归 |
| 1 至 6 | 杭州、苏州、扬州、清江浦、通州、全境 |
| N / H | 切换昼夜 / 隐藏或显示工具栏 |
| 拖动 / Shift 加拖动 | 环绕 / 平移 |
| 滚轮或双指缩放 | 推近或拉远 |

## 工程复现

Linux 环境需要 Python 3.12、GNU Make、C++17、GDAL 命令行工具、curl 和带 libx264 的 FFmpeg。Blender 用于独立导入测试。成品可以直接使用。重新构建会联网取得 238 份地形与水面源数据，并重新生成展示文件。

```bash
make verify
python3 -m pip install -r requirements.txt
make all
make media-check
make blender
```

`make verify` 对照 [SHA256SUMS](SHA256SUMS) 检查发布文件，请在重新渲染前执行。不同 CPU、编译器和编码器可能产生细微差异。[场景检查](src/audit.py)核对地形、物件落点、通航净空与双向相机轨迹。[媒体检查](src/media_check.py)核对五幅动图循环、长图接缝并完整解码 MP4。
