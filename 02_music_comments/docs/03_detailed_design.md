# 系统详细设计报告

## 一、数据爬取详细设计

### 1.1 爬虫架构设计

数据爬取模块采用面向对象的设计方式，封装为NeteaseSpider类。爬虫的核心流程包括：请求发送、响应解析、数据提取、语种检测和数据存储五个步骤。

#### 1.1.1 爬虫类结构

```python
class NeteaseSpider:
    """网易云音乐爬虫类"""
    
    # 类属性
    headers: dict          # HTTP请求头
    session: Session       # 请求会话
    base_url: str          # API基础URL
    language_map: dict     # 语种映射表
    
    # 核心方法
    def __init__(self)                           # 初始化配置
    def _encrypt_params(self, text)              # 参数加密
    def get_playlist_songs(self, playlist_id)    # 获取歌单歌曲
    def get_song_detail(self, song_id)           # 获取歌曲详情
    def get_song_comments(self, song_id)         # 获取评论数据
    def detect_language(self, song_name, artist) # 语种检测
    def crawl_top_songs(self, count)             # 批量采集
    def save_to_csv(self, data, filepath)        # 保存数据
```

### 1.2 爬取流程设计

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           爬取流程图                                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│    ┌─────────┐                                                          │
│    │  开始   │                                                          │
│    └────┬────┘                                                          │
│         │                                                               │
│         ▼                                                               │
│    ┌─────────────┐                                                      │
│    │ 初始化爬虫  │                                                      │
│    │ 配置请求头  │                                                      │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐     ┌─────────────┐                                 │
│    │ 获取语种    │────▶│ 遍历歌单ID  │                                 │
│    │ 歌单列表    │     │   列表      │                                 │
│    └─────────────┘     └──────┬──────┘                                 │
│                               │                                         │
│                               ▼                                         │
│                        ┌─────────────┐                                 │
│                        │ 获取歌单中  │                                 │
│                        │ 的歌曲列表  │                                 │
│                        └──────┬──────┘                                 │
│                               │                                         │
│         ┌─────────────────────┼─────────────────────┐                  │
│         │                     │                     │                  │
│         ▼                     ▼                     ▼                  │
│  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐            │
│  │ 获取歌曲    │      │ 获取评论    │      │ 检测语种    │            │
│  │ 详细信息    │      │ 统计数据    │      │             │            │
│  └──────┬──────┘      └──────┬──────┘      └──────┬──────┘            │
│         │                     │                     │                  │
│         └─────────────────────┼─────────────────────┘                  │
│                               │                                         │
│                               ▼                                         │
│                        ┌─────────────┐                                 │
│                        │ 整合数据    │                                 │
│                        │ 添加到列表  │                                 │
│                        └──────┬──────┘                                 │
│                               │                                         │
│                               ▼                                         │
│                        ┌─────────────┐      否                         │
│                        │ 是否还有    │─────────┐                       │
│                        │ 更多歌曲？  │         │                       │
│                        └──────┬──────┘         │                       │
│                               │ 是             │                       │
│                               │◀───────────────┘                       │
│                               │                                         │
│                               ▼                                         │
│                        ┌─────────────┐                                 │
│                        │ 随机延时    │                                 │
│                        │ (反爬策略)  │                                 │
│                        └──────┬──────┘                                 │
│                               │                                         │
│                               ▼                                         │
│                        ┌─────────────┐                                 │
│                        │ 保存到CSV   │                                 │
│                        └──────┬──────┘                                 │
│                               │                                         │
│                               ▼                                         │
│                        ┌─────────┐                                     │
│                        │  结束   │                                     │
│                        └─────────┘                                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**图1-1 数据爬取流程图**

### 1.3 反爬虫策略设计

为了避免被网站封禁，系统采用以下反爬虫策略：

| 策略 | 实现方式 | 说明 |
|------|----------|------|
| 请求头伪装 | 设置User-Agent、Referer | 模拟浏览器请求 |
| 随机延时 | time.sleep(random.uniform(0.5, 1.5)) | 控制请求频率 |
| 会话保持 | requests.Session() | 保持Cookie状态 |
| 参数加密 | AES加密 | 符合API要求 |

### 1.4 语种检测算法

```python
def detect_language(self, song_name, artist):
    """基于字符统计的语种检测算法"""
    text = song_name + artist
    
    # 统计各语种字符数量
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    japanese_chars = sum(1 for c in text if '\u3040' <= c <= '\u30ff')
    korean_chars = sum(1 for c in text if '\uac00' <= c <= '\ud7af')
    
    total = len(text)
    if total == 0:
        return '其他'
    
    # 按比例判断语种
    if chinese_chars / total > 0.3:
        return '华语'
    elif japanese_chars / total > 0.1:
        return '日语'
    elif korean_chars / total > 0.1:
        return '韩语'
    elif text.isascii():
        return '英语'
    else:
        return '其他'
```

---

## 二、数据存储详细设计

### 2.1 存储架构设计

系统支持两种存储方式：本地文件存储和HDFS分布式存储。

```
┌─────────────────────────────────────────────────────────────────┐
│                        数据存储架构                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│    ┌─────────────────────────────────────────────────────┐     │
│    │                   HDFSManager                        │     │
│    ├─────────────────────────────────────────────────────┤     │
│    │                                                      │     │
│    │   ┌─────────────┐         ┌─────────────┐          │     │
│    │   │  本地文件   │◀───────▶│    HDFS     │          │     │
│    │   │   存储      │ upload  │   分布式    │          │     │
│    │   │  (CSV/JSON) │ download│    存储     │          │     │
│    │   └─────────────┘         └─────────────┘          │     │
│    │         │                        │                  │     │
│    │         │                        │                  │     │
│    │         ▼                        ▼                  │     │
│    │   ┌─────────────┐         ┌─────────────┐          │     │
│    │   │   Pandas    │         │   Spark     │          │     │
│    │   │   读写      │         │   读写      │          │     │
│    │   └─────────────┘         └─────────────┘          │     │
│    │                                                      │     │
│    └─────────────────────────────────────────────────────┘     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**图2-1 数据存储架构图**

### 2.2 数据文件结构设计

#### 2.2.1 原始数据文件结构
```
data/
├── raw/
│   └── netease_songs_raw.csv      # 原始采集数据
├── processed/
│   └── netease_songs_processed.csv # 处理后数据
└── sample_data.csv                 # 示例数据
```

#### 2.2.2 CSV文件格式
```csv
song_id,song_name,artist,album,language,comment_count,hot_comments,play_count,duration,publish_date,like_count,genre
1001,晴天,周杰伦,叶惠美,华语,2856432,15,985632145,269000,1057939200000,156789,流行
```

### 2.3 HDFS操作接口设计

| 方法名 | 参数 | 返回值 | 功能描述 |
|--------|------|--------|----------|
| connect() | - | bool | 建立HDFS连接 |
| upload_file() | local_path, hdfs_path | bool | 上传文件到HDFS |
| download_file() | hdfs_path, local_path | bool | 从HDFS下载文件 |
| list_directory() | hdfs_path | list | 列出目录内容 |
| create_directory() | hdfs_path | bool | 创建目录 |
| delete() | hdfs_path, recursive | bool | 删除文件/目录 |
| spark_read_csv() | hdfs_path | DataFrame | Spark读取CSV |
| spark_write_csv() | df, hdfs_path | - | Spark写入CSV |

---

## 三、数据分析详细设计

### 3.1 分析流程设计

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          数据分析流程图                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│    ┌─────────┐                                                          │
│    │  开始   │                                                          │
│    └────┬────┘                                                          │
│         │                                                               │
│         ▼                                                               │
│    ┌─────────────┐                                                      │
│    │ 加载处理后  │                                                      │
│    │   数据      │                                                      │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 描述性统计  │  计算均值、中位数、标准差、分位数等                 │
│    │   分析      │                                                      │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 分布分析    │  计算偏度、峰度、正态性检验                         │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 相关性分析  │  Pearson相关、Spearman秩相关                        │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 假设检验    │  ANOVA、卡方检验、t检验                             │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 聚类分析    │  K-Means聚类                                        │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 回归分析    │  线性回归、随机森林回归                             │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────────┐                                                      │
│    │ 生成结论    │                                                      │
│    └──────┬──────┘                                                      │
│           │                                                             │
│           ▼                                                             │
│    ┌─────────┐                                                          │
│    │  结束   │                                                          │
│    └─────────┘                                                          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**图3-1 数据分析流程图**

### 3.2 统计分析算法设计

#### 3.2.1 描述性统计算法

```python
def descriptive_stats(self):
    """描述性统计分析"""
    # 按语种分组计算统计量
    language_stats = self.df.groupby('language').agg({
        'comment_count': ['count', 'mean', 'median', 'std', 'min', 'max'],
        'hot_comments': ['mean', 'sum'],
    })
    return language_stats
```

#### 3.2.2 单因素方差分析(ANOVA)算法

ANOVA用于检验不同语种歌曲的评论数均值是否存在显著差异。

**原假设H0**：μ华语 = μ英语 = μ日语 = μ韩语 = μ粤语（各语种评论数均值相等）

**备择假设H1**：至少有两个语种的评论数均值不相等

**F统计量计算**：
$$F = \frac{MSB}{MSW} = \frac{组间均方}{组内均方}$$

```python
def hypothesis_testing(self):
    """假设检验 - ANOVA"""
    from scipy.stats import f_oneway
    
    # 按语种分组
    groups = [group['comment_count'].values 
              for name, group in self.df.groupby('language')]
    
    # 单因素方差分析
    f_stat, p_value = f_oneway(*groups)
    
    # 判断结论
    if p_value < 0.05:
        conclusion = "拒绝H0，不同语种评论数存在显著差异"
    else:
        conclusion = "接受H0，无显著差异"
    
    return f_stat, p_value, conclusion
```

#### 3.2.3 K-Means聚类算法

```python
def clustering_analysis(self, n_clusters=5):
    """K-Means聚类分析"""
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    
    # 选择特征
    features = ['comment_count', 'hot_comments', 'duration']
    X = self.df[features].dropna()
    
    # 标准化
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # K-Means聚类
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    clusters = kmeans.fit_predict(X_scaled)
    
    return clusters, kmeans.cluster_centers_
```

#### 3.2.4 线性回归算法

```python
def regression_analysis(self):
    """线性回归分析"""
    from sklearn.linear_model import LinearRegression
    from sklearn.model_selection import train_test_split
    
    # 准备数据
    X = self.df[['language_encoded', 'duration', 'hot_comments']]
    y = self.df['comment_count']
    
    # 划分训练测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # 训练模型
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    # 评估模型
    r2 = model.score(X_test, y_test)
    
    return model, r2
```

---

## 四、数据可视化详细设计

### 4.1 图表类型设计

系统设计了10种以上的图表类型，覆盖不同的分析需求：

| 序号 | 图表类型 | 用途 | 实现库 |
|------|----------|------|--------|
| 1 | 柱状图 | 各语种歌曲数量/平均评论数对比 | Pyecharts |
| 2 | 饼图 | 语种分布占比 | Pyecharts |
| 3 | 折线图 | 评论数年度趋势 | Pyecharts |
| 4 | 散点图 | 播放数与评论数关系 | Pyecharts |
| 5 | 箱线图 | 各语种评论数分布 | Pyecharts |
| 6 | 热力图 | 语种与评论等级分布 | Pyecharts |
| 7 | 雷达图 | 多维度对比 | Pyecharts |
| 8 | 漏斗图 | 评论等级分布 | Pyecharts |
| 9 | 词云图 | 热门歌手展示 | Pyecharts |
| 10 | 直方图 | 评论数分布 | Matplotlib |
| 11 | 小提琴图 | 分布形态展示 | Matplotlib |
| 12 | 相关性热力图 | 变量相关性 | Seaborn |

### 4.2 Pyecharts图表实现

```python
def chart_avg_comments_bar(self):
    """各语种平均评论数柱状图"""
    from pyecharts.charts import Bar
    from pyecharts import options as opts
    
    # 计算各语种平均评论数
    data = self.df.groupby('language')['comment_count'].mean()
    data = data.sort_values(ascending=False)
    
    # 创建柱状图
    bar = (
        Bar(init_opts=opts.InitOpts(width="900px"))
        .add_xaxis(data.index.tolist())
        .add_yaxis("平均评论数", [round(v, 0) for v in data.values])
        .set_global_opts(
            title_opts=opts.TitleOpts(title="各语种歌曲平均评论数对比"),
            xaxis_opts=opts.AxisOpts(name="语种"),
            yaxis_opts=opts.AxisOpts(name="平均评论数"),
        )
    )
    return bar
```

### 4.3 Matplotlib图表实现

```python
def matplotlib_charts(self):
    """Matplotlib统计图表"""
    import matplotlib.pyplot as plt
    import seaborn as sns
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # 图1: 直方图
    ax1 = axes[0, 0]
    for lang in self.df['language'].unique():
        data = self.df[self.df['language'] == lang]['comment_count']
        ax1.hist(data, bins=30, alpha=0.5, label=lang)
    ax1.set_title('各语种评论数分布')
    ax1.legend()
    
    # 图2: 箱线图
    ax2 = axes[0, 1]
    self.df.boxplot(column='comment_count', by='language', ax=ax2)
    
    # 图3: 小提琴图
    ax3 = axes[1, 0]
    # ... 小提琴图实现
    
    # 图4: 相关性热力图
    ax4 = axes[1, 1]
    corr = self.df.select_dtypes(include=[np.number]).corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax4)
    
    plt.savefig('output/charts/matplotlib_charts.png')
```

---

## 五、数据结构设计

### 5.1 核心数据结构

#### 5.1.1 歌曲数据结构

```python
@dataclass
class SongData:
    """歌曲数据结构"""
    song_id: int           # 歌曲ID
    song_name: str         # 歌曲名称
    artist: str            # 歌手
    album: str             # 专辑
    language: str          # 语种
    comment_count: int     # 评论数
    hot_comments: int      # 热评数
    play_count: int        # 播放数
    duration: int          # 时长(ms)
    publish_date: int      # 发布时间戳
    like_count: int        # 点赞数
    genre: str             # 流派
```

#### 5.1.2 分析结果数据结构

```python
@dataclass
class AnalysisResult:
    """分析结果数据结构"""
    descriptive: dict      # 描述性统计结果
    distribution: dict     # 分布分析结果
    correlation: DataFrame # 相关矩阵
    hypothesis: dict       # 假设检验结果
    clustering: dict       # 聚类结果
    regression: dict       # 回归结果
    conclusions: list      # 分析结论
```

### 5.2 DataFrame列结构

| 列名 | 数据类型 | 说明 | 来源 |
|------|----------|------|------|
| song_id | int64 | 歌曲ID | 原始 |
| song_name | object | 歌曲名称 | 原始 |
| artist | object | 歌手 | 原始 |
| album | object | 专辑 | 原始 |
| language | object | 语种 | 原始 |
| comment_count | int64 | 评论数 | 原始 |
| hot_comments | int64 | 热评数 | 原始 |
| play_count | int64 | 播放数 | 原始 |
| duration | int64 | 时长 | 原始 |
| publish_date | datetime64 | 发布日期 | 转换 |
| like_count | int64 | 点赞数 | 原始 |
| genre | object | 流派 | 原始 |
| publish_year | int64 | 发布年份 | 派生 |
| publish_month | int64 | 发布月份 | 派生 |
| duration_min | float64 | 时长(分钟) | 派生 |
| comment_count_normalized | float64 | 归一化评论数 | 派生 |
| language_encoded | int64 | 语种编码 | 派生 |
| language_华语 | uint8 | 独热编码 | 派生 |
| language_英语 | uint8 | 独热编码 | 派生 |
| language_日语 | uint8 | 独热编码 | 派生 |
| language_韩语 | uint8 | 独热编码 | 派生 |
| language_粤语 | uint8 | 独热编码 | 派生 |
| comment_rate | float64 | 评论率 | 派生 |
| hot_comment_ratio | float64 | 热评比例 | 派生 |
| comment_level | category | 评论等级 | 派生 |

---

## 六、详细设计总结

本详细设计报告从数据爬取、数据存储、数据分析、数据可视化四个方面详细阐述了系统的实现方案。

在数据爬取方面，设计了完整的爬虫架构和反爬虫策略；在数据存储方面，支持本地文件和HDFS分布式存储；在数据分析方面，实现了描述统计、假设检验、聚类分析、回归分析等多种分析方法；在数据可视化方面，设计了10种以上的图表类型。

系统采用面向对象的设计方式，数据结构清晰，算法合理简洁，能够满足系统需求。
