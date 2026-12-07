# 系统功能设计报告

## 一、数据爬取功能设计

### 1.1 功能概述

数据爬取模块负责从网易云音乐平台自动化采集歌曲信息和评论数据。模块采用Python的requests库实现HTTP请求，支持按语种分类批量采集数据。

### 1.2 核心功能实现

#### 1.2.1 歌单歌曲获取

```python
def get_playlist_songs(self, playlist_id):
    """获取歌单中的歌曲列表"""
    url = f"{self.base_url}/api/playlist/detail"
    params = {'id': playlist_id}
    
    response = self.session.get(url, headers=self.headers, params=params)
    data = response.json()
    
    if data.get('code') == 200:
        tracks = data.get('result', {}).get('tracks', [])
        return [{'id': t['id'], 'name': t['name']} for t in tracks]
    return []
```

#### 1.2.2 歌曲详情获取

```python
def get_song_detail(self, song_id):
    """获取歌曲详细信息"""
    url = f"{self.base_url}/api/song/detail"
    params = {'ids': f'[{song_id}]'}
    
    response = self.session.get(url, headers=self.headers, params=params)
    data = response.json()
    
    if data.get('code') == 200 and data.get('songs'):
        song = data['songs'][0]
        return {
            'song_id': song['id'],
            'song_name': song['name'],
            'artist': '/'.join([a['name'] for a in song.get('artists', [])]),
            'album': song.get('album', {}).get('name', ''),
            'duration': song.get('duration', 0),
            'publish_date': song.get('album', {}).get('publishTime', 0)
        }
    return None
```

#### 1.2.3 评论数据获取

```python
def get_song_comments(self, song_id, limit=20):
    """获取歌曲评论信息"""
    url = f"{self.base_url}/api/v1/resource/comments/R_SO_4_{song_id}"
    params = {'limit': limit, 'offset': 0}
    
    response = self.session.get(url, headers=self.headers, params=params)
    data = response.json()
    
    if data.get('code') == 200:
        return {
            'comment_count': data.get('total', 0),
            'hot_comments': len(data.get('hotComments', []))
        }
    return {'comment_count': 0, 'hot_comments': 0}
```

### 1.3 反爬虫技术实现

```python
class NeteaseSpider:
    def __init__(self):
        # 请求头伪装
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://music.163.com/',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        # 会话保持
        self.session = requests.Session()
    
    def crawl_with_delay(self):
        # 随机延时，避免请求过快
        time.sleep(random.uniform(0.5, 1.5))
```

---

## 二、数据存储和查询功能设计

### 2.1 本地文件存储

#### 2.1.1 CSV文件存储

```python
def save_to_csv(self, data, filepath):
    """保存数据到CSV文件"""
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    logger.info(f"数据已保存到 {filepath}，共 {len(df)} 条记录")
    return df
```

#### 2.1.2 数据加载

```python
def load_data(self, filepath):
    """从CSV加载数据"""
    df = pd.read_csv(filepath)
    logger.info(f"加载数据: {len(df)} 条记录, {len(df.columns)} 个字段")
    return df
```

### 2.2 HDFS分布式存储

#### 2.2.1 HDFS连接

```python
def connect(self):
    """建立HDFS连接"""
    from hdfs import InsecureClient
    self.client = InsecureClient(self.hdfs_url, user=self.user)
    logger.info(f"HDFS连接成功: {self.hdfs_url}")
```

#### 2.2.2 文件上传下载

```python
def upload_file(self, local_path, hdfs_path):
    """上传文件到HDFS"""
    self.client.upload(hdfs_path, local_path, overwrite=True)
    logger.info(f"文件上传成功: {local_path} -> {hdfs_path}")

def download_file(self, hdfs_path, local_path):
    """从HDFS下载文件"""
    self.client.download(hdfs_path, local_path, overwrite=True)
    logger.info(f"文件下载成功: {hdfs_path} -> {local_path}")
```

#### 2.2.3 Spark读取HDFS

```python
def spark_read_csv(self, hdfs_path):
    """使用Spark读取HDFS上的CSV文件"""
    df = self.spark.read.csv(hdfs_path, header=True, inferSchema=True)
    logger.info(f"Spark读取HDFS成功: {df.count()} 条记录")
    return df
```

---

## 三、数据分析功能设计

### 3.1 数据清洗与预处理

#### 3.1.1 缺失值处理

```python
def handle_missing_values(self, df):
    """处理缺失值"""
    # 数值型字段用中位数填充
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df[col].isnull().sum() > 0:
            median_val = df[col].median()
            df[col].fillna(median_val, inplace=True)
    
    # 分类型字段用众数填充
    categorical_cols = df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        if df[col].isnull().sum() > 0:
            mode_val = df[col].mode()[0]
            df[col].fillna(mode_val, inplace=True)
    
    return df
```

#### 3.1.2 异常值处理

```python
def handle_outliers(self, df, columns, method='iqr'):
    """使用IQR方法处理异常值"""
    for col in columns:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        
        # 将异常值截断到边界
        df[col] = df[col].clip(lower, upper)
    
    return df
```

#### 3.1.3 数据编码

```python
def label_encode(self, df, columns):
    """标签编码"""
    from sklearn.preprocessing import LabelEncoder
    
    for col in columns:
        le = LabelEncoder()
        df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
    return df

def one_hot_encode(self, df, columns):
    """独热编码"""
    for col in columns:
        dummies = pd.get_dummies(df[col], prefix=col)
        df = pd.concat([df, dummies], axis=1)
    return df
```

### 3.2 统计分析功能

#### 3.2.1 描述性统计

```python
def descriptive_stats(self):
    """描述性统计分析"""
    language_stats = self.df.groupby('language').agg({
        'comment_count': ['count', 'mean', 'median', 'std', 'min', 'max'],
        'hot_comments': ['mean', 'sum'],
    })
    return language_stats
```

#### 3.2.2 假设检验

```python
def hypothesis_testing(self):
    """假设检验 - ANOVA和卡方检验"""
    from scipy.stats import f_oneway, chi2_contingency
    
    # 单因素方差分析
    groups = [group['comment_count'].values 
              for name, group in self.df.groupby('language')]
    f_stat, p_value = f_oneway(*groups)
    
    # 卡方检验
    contingency = pd.crosstab(self.df['language'], self.df['comment_level'])
    chi2, p_chi, dof, expected = chi2_contingency(contingency)
    
    return {'anova': (f_stat, p_value), 'chi2': (chi2, p_chi)}
```

---

## 四、数据可视化功能设计

### 4.1 Pyecharts图表实现

#### 图表1：各语种歌曲数量柱状图

```python
def chart_language_count_bar(self):
    """各语种歌曲数量分布"""
    data = self.df['language'].value_counts()
    
    bar = (
        Bar(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="900px"))
        .add_xaxis(data.index.tolist())
        .add_yaxis("歌曲数量", data.values.tolist(), color="#5470c6")
        .set_global_opts(
            title_opts=opts.TitleOpts(title="各语种歌曲数量分布"),
            xaxis_opts=opts.AxisOpts(name="语种"),
            yaxis_opts=opts.AxisOpts(name="数量"),
        )
    )
    return bar
```

#### 图表2：各语种平均评论数柱状图

```python
def chart_avg_comments_bar(self):
    """各语种平均评论数"""
    data = self.df.groupby('language')['comment_count'].mean().sort_values(ascending=False)
    
    bar = (
        Bar(init_opts=opts.InitOpts(width="900px"))
        .add_xaxis(data.index.tolist())
        .add_yaxis("平均评论数", [round(v, 0) for v in data.values], color="#91cc75")
        .set_global_opts(
            title_opts=opts.TitleOpts(title="各语种歌曲平均评论数对比"),
        )
    )
    return bar
```

#### 图表3：语种分布饼图

```python
def chart_language_pie(self):
    """语种分布饼图"""
    data = self.df['language'].value_counts()
    data_pair = [(k, v) for k, v in zip(data.index, data.values)]
    
    pie = (
        Pie(init_opts=opts.InitOpts(width="900px"))
        .add("", data_pair, radius=["30%", "70%"])
        .set_global_opts(title_opts=opts.TitleOpts(title="歌曲语种分布"))
        .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)"))
    )
    return pie
```

#### 图表4：评论数分布箱线图

```python
def chart_comments_boxplot(self):
    """各语种评论数箱线图"""
    # 筛选数据量足够的语种
    language_counts = self.df['language'].value_counts()
    valid_languages = language_counts[language_counts >= 5].index.tolist()
    
    data = [self.df[self.df['language'] == lang]['comment_count'].tolist() 
            for lang in valid_languages]
    
    boxplot = Boxplot(init_opts=opts.InitOpts(width="900px"))
    boxplot.add_xaxis(valid_languages)
    boxplot.add_yaxis("评论数", boxplot.prepare_data(data))
    boxplot.set_global_opts(title_opts=opts.TitleOpts(title="各语种评论数分布箱线图"))
    return boxplot
```

#### 图表5：散点图

```python
def chart_scatter_comments_plays(self):
    """评论数与播放数关系散点图"""
    scatter = (
        Scatter(init_opts=opts.InitOpts(width="900px"))
        .add_xaxis(self.df['play_count'].tolist())
        .add_yaxis("评论数", self.df['comment_count'].tolist())
        .set_global_opts(
            title_opts=opts.TitleOpts(title="播放数与评论数关系"),
            xaxis_opts=opts.AxisOpts(name="播放数", type_="value"),
        )
    )
    return scatter
```

#### 图表6：折线图

```python
def chart_trend_line(self):
    """各语种评论数年度趋势"""
    trend = self.df.groupby(['publish_year', 'language'])['comment_count'].mean().unstack()
    
    line = Line(init_opts=opts.InitOpts(width="900px"))
    line.add_xaxis(trend.index.tolist())
    
    for lang in trend.columns:
        line.add_yaxis(lang, trend[lang].fillna(0).round(0).tolist(), is_smooth=True)
    
    line.set_global_opts(title_opts=opts.TitleOpts(title="各语种歌曲评论数年度趋势"))
    return line
```

#### 图表7：热力图

```python
def chart_heatmap(self):
    """语种与评论等级热力图"""
    cross = pd.crosstab(self.df['language'], self.df['comment_level'])
    
    x_data = cross.columns.tolist()
    y_data = cross.index.tolist()
    value = [[i, j, int(cross.iloc[j, i])] for i in range(len(x_data)) for j in range(len(y_data))]
    
    heatmap = (
        HeatMap(init_opts=opts.InitOpts(width="900px"))
        .add_xaxis(x_data)
        .add_yaxis("", y_data, value)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="语种与评论等级分布热力图"),
            visualmap_opts=opts.VisualMapOpts(),
        )
    )
    return heatmap
```

#### 图表8：雷达图

```python
def chart_radar(self):
    """各语种多维度对比雷达图"""
    metrics = ['comment_count', 'hot_comments', 'duration']
    radar_data = self.df.groupby('language')[metrics].mean()
    radar_data = (radar_data - radar_data.min()) / (radar_data.max() - radar_data.min())
    
    schema = [opts.RadarIndicatorItem(name=col, max_=1) for col in metrics]
    
    radar = Radar(init_opts=opts.InitOpts(width="900px"))
    radar.add_schema(schema=schema)
    
    for lang in radar_data.index[:5]:
        radar.add(lang, [radar_data.loc[lang].tolist()])
    
    radar.set_global_opts(title_opts=opts.TitleOpts(title="各语种多维度对比"))
    return radar
```

#### 图表9：漏斗图

```python
def chart_funnel(self):
    """评论数等级漏斗图"""
    data = self.df['comment_level'].value_counts()
    data_pair = [(str(k), int(v)) for k, v in zip(data.index, data.values)]
    
    funnel = (
        Funnel(init_opts=opts.InitOpts(width="900px"))
        .add("评论等级", data_pair)
        .set_global_opts(title_opts=opts.TitleOpts(title="歌曲评论数等级分布"))
    )
    return funnel
```

#### 图表10：词云图

```python
def chart_wordcloud(self):
    """热门歌手词云"""
    artist_counts = self.df['artist'].value_counts().head(100)
    data = [(k, int(v)) for k, v in zip(artist_counts.index, artist_counts.values)]
    
    wordcloud = (
        WordCloud(init_opts=opts.InitOpts(width="900px"))
        .add("", data, word_size_range=[15, 80])
        .set_global_opts(title_opts=opts.TitleOpts(title="热门歌手词云"))
    )
    return wordcloud
```

### 4.2 Matplotlib图表实现

```python
def matplotlib_charts(self):
    """Matplotlib统计图表"""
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
    ax2.set_title('各语种评论数箱线图')
    
    # 图3: 小提琴图
    ax3 = axes[1, 0]
    languages = self.df['language'].unique()
    data_violin = [self.df[self.df['language'] == l]['comment_count'].values for l in languages]
    ax3.violinplot(data_violin)
    ax3.set_title('各语种评论数小提琴图')
    
    # 图4: 相关性热力图
    ax4 = axes[1, 1]
    corr = self.df.select_dtypes(include=[np.number]).corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax4)
    ax4.set_title('变量相关性热力图')
    
    plt.savefig('output/charts/matplotlib_charts.png')
```

---

## 五、实时更新功能设计

### 5.1 定时任务设计

```python
import schedule
import time

def scheduled_update():
    """定时更新任务"""
    # 1. 采集新数据
    spider = NeteaseSpider()
    new_data = spider.crawl_top_songs(count=1000)
    
    # 2. 数据处理
    processor = DataProcessor()
    df = processor.process(new_data)
    
    # 3. 更新分析
    analyzer = DataAnalyzer(df)
    analyzer.run_full_analysis()
    
    # 4. 更新图表
    visualizer = DataVisualizer(df)
    visualizer.generate_all_charts()

# 每天凌晨2点执行更新
schedule.every().day.at("02:00").do(scheduled_update)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### 5.2 增量更新设计

```python
def incremental_update(self, new_data_path, existing_data_path):
    """增量数据更新"""
    # 加载现有数据
    existing_df = pd.read_csv(existing_data_path)
    
    # 加载新数据
    new_df = pd.read_csv(new_data_path)
    
    # 合并数据（去重）
    merged_df = pd.concat([existing_df, new_df])
    merged_df = merged_df.drop_duplicates(subset=['song_id'], keep='last')
    
    # 保存更新后的数据
    merged_df.to_csv(existing_data_path, index=False)
    
    return merged_df
```

---

## 六、图表汇总

本系统共实现了以下图表类型：

| 序号 | 图表名称 | 图表类型 | 实现库 | 用途 |
|------|----------|----------|--------|------|
| 1 | 各语种歌曲数量分布 | 柱状图 | Pyecharts | 展示各语种歌曲数量 |
| 2 | 各语种平均评论数对比 | 柱状图 | Pyecharts | 对比各语种评论活跃度 |
| 3 | 歌曲语种分布 | 饼图 | Pyecharts | 展示语种占比 |
| 4 | 各语种评论数分布 | 箱线图 | Pyecharts | 展示评论数分布特征 |
| 5 | 播放数与评论数关系 | 散点图 | Pyecharts | 分析两变量关系 |
| 6 | 评论数年度趋势 | 折线图 | Pyecharts | 展示时间趋势 |
| 7 | 语种与评论等级分布 | 热力图 | Pyecharts | 展示二维分布 |
| 8 | 各语种多维度对比 | 雷达图 | Pyecharts | 多维度综合对比 |
| 9 | 评论数等级分布 | 漏斗图 | Pyecharts | 展示等级分布 |
| 10 | 热门歌手词云 | 词云图 | Pyecharts | 展示热门歌手 |
| 11 | 各语种评论数分布 | 直方图 | Matplotlib | 展示分布形态 |
| 12 | 各语种评论数箱线图 | 箱线图 | Matplotlib | 展示分布特征 |
| 13 | 各语种评论数小提琴图 | 小提琴图 | Matplotlib | 展示分布密度 |
| 14 | 变量相关性热力图 | 热力图 | Seaborn | 展示变量相关性 |
