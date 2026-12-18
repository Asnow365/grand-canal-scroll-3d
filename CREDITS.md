# 由舆图到三维长卷

## 读图依据

本卷以中国测绘学会刊载的[《中华舆图志》之《京杭运河全图》](https://www.csgpc.org/detail/23394.html)所示局部和著录为依据。国家测绘档案资料馆藏本约绘于 1881 至 1901 年间，纵 20 厘米、横 798 厘米。手卷上东下西，左北右南，浅绿色水面由棕线勾岸，黄河另敷黄色。红墨和黑墨书写不同内容，里程、水情、闸名都在画中。

我们借用这些方向与色彩关系，以朱色标示游览入口。原图中并见黄河北徙后的干流与淤黄河故道。模型按现代水面处理，保留山东交会一带的赭黄河色，未复画整条故道。图上的历史小字和逐闸里程也未逐字重录。沿岸景物参照地方地标和漕运生活造型，包含不同时代的元素。

另取纽约大都会艺术博物馆藏[《大运河地图（从北京至长江）》](https://www.metmuseum.org/art/collection/search/72326)五段作为旁证。它的画幅和方向与主参考不同。[参考图与说明](reference/README.md)标明每段图像的范围。图像来自 The Metropolitan Museum of Art, New York，藏品号 2003.417，CC0。

## 地形与水面

- 高程使用 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) 的 GeoTIFF 图层。第 9 级，横向 419–429，纵向 192–212，共 231 张。Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data courtesy of the U.S. National Oceanic and Atmospheric Administration. 具体来源与许可见 [Tilezen 数据说明](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md)及[署名表](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。
- 常年水面参考 [JRC Global Surface Water v1.4](https://global-surface-water.appspot.com/download)，Occurrence，1984–2021，六幅栅格。Source EC JRC/Google. Pekel, J.-F., Cottam, A., Gorelick, N. & Belward, A. S. (2016). [High-resolution mapping of global surface water and its long-term changes](https://doi.org/10.1038/nature20584). *Nature* 540, 418–422. 经重投影、平均采样后选取出现频率 ≥ 36% 的像元，按地貌取舍。海岸补充使用 [Natural Earth 1:10m Land](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/) 公有领域数据。

[输入校验表](src/inputs.sha256)收录 238 份源文件。平面采用 WGS84 等距圆柱投影，中央经线 118.6°E，原点与标准纬度 35.1°N。地形底图东西宽 653 千米，南北长 1,241.8 千米。网格间距 200 米。模型 X 轴向北，Z 轴向东，Y 轴向上。

## 从钱塘江到通惠河

[控制点表](src/places.tsv)记录 80 个手工选取的位置。[寻路程序](src/river.py)把相邻两点之间的搜索范围限定在走廊内，在 50 米网格上优先连接水面出现频率高的像元。平滑前 27,789 个采样点中，约 56.8% 落在水面频率不低于 25% 的像元上。这个比例描述采样点的水面覆盖，不能用来度量河线精度。细窄、断流、改线或有多条并行河道的地段，路径可能跨过陆地或借用支流。镇江至瓜洲按渡江处理。

沿线平滑重采样后保留 7,678 个点。为使桥孔、船只和城镇在远景中清晰可读，将航道拓宽，在主要埠头附近局部取直。水面统一为零高程，闸门固定敞开，未模拟各段高差、调水与季节变化。山体起伏、建筑和人物各有不同的夸张比例。全景不可用于测量或航行。

[北向全图](Canal-Atlas.jpg)采用垂直俯视。[横卷](Canal-Scroll.jpg)沿运河的走向调整投影，将远离中线的河弯收进画幅。两张图、影片和游览程序使用同一个场景。

## 造型和声音

本卷沿用系列的基础绘制程序，单独制作拱宸桥、清江浦与南旺闸区、虎丘塔、东关城楼、燃灯塔、粮仓、水阁和漕船等模型。GLB 保留几何、顶点色、舟船起伏、人物小动作和北上相机。水光、远山烟色、日月与灯影由展示片和游览程序各自计算。

《一水通京》以 F 宫为调式中心，取徵、羽、商、角、宫五音为动机。曲笛点出水市，二胡铺开江面，箫声收在通州。乐器音色、桨声、闸木和钟声均由[配乐程序](src/music.py)合成。
