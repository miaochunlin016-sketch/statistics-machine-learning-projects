# Comment Volume and Song Language: A Study of NetEase Cloud Music

## 1. Background and Approach

### 1.1 Background

NetEase Cloud Music is one of the leading music streaming platforms in China and has developed a distinctive comment culture. Songs in different languages show different levels of user engagement, and this project applies statistical methods to examine the relationship between a song's language and the number of comments it receives.

### 1.2 Requirements

- Characterize the distribution of comment volume across languages
- Quantify how much language explains differences in commenting behaviour
- Provide data support for content operations on music platforms

### 1.3 Core Questions

1. Do average comment counts differ significantly across song languages?
2. Which language attracts the most comments?
3. Is the relationship between language and comment volume statistically significant?
4. Can song language be used to predict comment popularity?

### 1.4 Main Features

- Data collection: a Python crawler that collects song and comment metadata from NetEase Cloud Music
- Storage: HDFS for distributed storage of large-scale data
- Processing: cleaning, type conversion, encoding, feature engineering
- Analysis: descriptive statistics, hypothesis testing, clustering, regression
- Visualization: more than ten interactive charts
- Parallel computing: PySpark for large-scale aggregation

### 1.5 Methods

| Analysis               | Method                                                         |
| ---------------------- | -------------------------------------------------------------- |
| Descriptive statistics | mean, median, standard deviation, quantiles                    |
| Correlation            | Pearson and Spearman correlation                               |
| Hypothesis testing     | one-way ANOVA, chi-square independence test, two-sample t-test |
| Clustering             | K-Means                                                        |
| Regression             | linear regression, random forest regression                    |

### 1.6 Deliverables

- Interactive charts exported as Pyecharts HTML
- Markdown analysis reports
- Processing logs
- Operational recommendations

## 2. Project Structure

- crawler/: netease_spider.py, the crawler for NetEase Cloud Music
- processing/: data_processor.py, cleaning, conversion and encoding
- analysis/: analyzer.py, descriptive statistics, hypothesis tests, clustering and regression
- visualization/: visualizer.py, generation of more than ten charts
- spark_jobs/: spark_analysis.py, PySpark aggregation, correlation and clustering
- hdfs_simulation/: a local HDFS-style directory layout with raw and output folders
- docs/: six design and reporting documents, from requirements analysis to summary
- main.py: entry point that runs collection, processing, analysis and visualization in sequence
- run_demo.py: demo pipeline over sample data
- hdfs_demo.py: HDFS simulation demo
- hdfs_operations.py: HDFS upload, download and directory operations
- requirements.txt: dependency list

Raw and processed datasets are not included in this repository. See section 5 for how to regenerate them.

## 3. Tech Stack

| Layer              | Tools                                 |
| ------------------ | ------------------------------------- |
| Collection         | Python requests, PyCryptodome         |
| Storage            | HDFS (Hadoop Distributed File System) |
| Processing         | pandas, NumPy, scikit-learn           |
| Analysis           | SciPy, scikit-learn                   |
| Visualization      | Pyecharts, Matplotlib, Seaborn        |
| Parallel computing | PySpark                               |

## 4. Data Fields

| No. | Field         | Description                                          | Type   |
| --- | ------------- | ---------------------------------------------------- | ------ |
| 1   | song_id       | unique song identifier                               | int    |
| 2   | song_name     | song title                                           | string |
| 3   | artist        | artist                                               | string |
| 4   | album         | album                                                | string |
| 5   | language      | Chinese, English, Japanese, Korean, Cantonese, other | string |
| 6   | comment_count | total number of comments                             | int    |
| 7   | hot_comments  | number of hot comments                               | int    |
| 8   | play_count    | play count                                           | int    |
| 9   | duration      | duration in milliseconds                             | int    |
| 10  | publish_date  | release timestamp                                    | long   |
| 11  | like_count    | number of likes                                      | int    |
| 12  | genre         | music genre                                          | string |

## 5. Quick Start

Install dependencies:

    pip install -r requirements.txt

Run the full pipeline:

    python main.py

Use the modules directly on your own data:

    from processing.data_processor import DataProcessor
    from analysis.analyzer import DataAnalyzer
    from visualization.visualizer import DataVisualizer
    
    processor = DataProcessor()
    df = processor.process('data/raw/netease_songs_raw.csv', 'data/processed/netease_songs_processed.csv')
    
    analyzer = DataAnalyzer(df)
    results = analyzer.run_full_analysis()
    
    visualizer = DataVisualizer(df)
    visualizer.generate_all_charts()

## 6. Modules

### 6.1 Collection (crawler/)

- Calls the NetEase Cloud Music API to collect song metadata
- Supports batch collection by language-specific playlists
- Assigns a language label to each song
- Uses randomised delays to reduce the risk of rate limiting

### 6.2 Processing (processing/)

- Cleaning: median imputation for numeric fields, mode imputation for categorical fields, duplicate removal on song_id, and IQR clipping for comment_count, play_count and duration
- Conversion: millisecond timestamps to datetime with derived publish_year and publish_month, duration to minutes
- Encoding: label encoding for language and artist, one-hot encoding for language, ordinal encoding for comment levels
- Feature engineering: comment_rate (comments per play), hot_comment_ratio, like_comment_ratio, and a five-bin comment_level

### 6.3 Analysis (analysis/)

- Descriptive statistics per language: count, mean, median, standard deviation, min, max
- Distribution diagnostics: skewness, kurtosis, coefficient of variation and a normality test
- Correlation: Pearson and Spearman between encoded language and comment_count
- Hypothesis testing: one-way ANOVA across languages, chi-square test of independence between language and comment_level, two-sample t-test between Chinese and English songs
- Clustering: K-Means over comment_count, hot_comments and duration, with the language distribution of each cluster
- Regression: linear regression and random forest regressing comment_count on encoded language, duration and hot_comments, reported with R-squared and RMSE

### 6.4 Visualization (visualization/)

Generates over ten charts: song count by language, average comment count by language, language share pie chart, comment count box plots, comment count against play count, comment trend by year, language by comment level heatmap, multi-dimensional radar chart, comment level funnel, artist word cloud, plus Matplotlib histograms, correlation heatmaps and violin plots.

### 6.5 HDFS (hdfs_operations.py)

- Upload and download files between the local filesystem and HDFS
- Create and remove directories
- Bridge Spark jobs to HDFS input and output paths

### 6.6 Parallel computing (spark_jobs/)

- Parallel cleaning with deduplication, null filling and 99th-percentile outlier filtering
- Grouped aggregation by language using approx percentile for the median
- Correlation matrix through Spark ML
- Distributed K-Means clustering
- Window functions ranking the top ten songs per language by comment count

## 7. Pipeline

Collection feeds HDFS, HDFS feeds cleaning and conversion, then analysis runs descriptive statistics and hypothesis tests, followed by clustering and regression, then visualization produces the charts and the report. Large-scale aggregation is delegated to PySpark at the analysis stage.

## 8. Expected Findings

These are hypotheses to be tested, not established results. Section 8.2 lists the caveats that limit how far they can be generalised.

1. Chinese-language songs receive the highest comment counts, reflecting a user base concentrated in mainland China
2. Comment volume differs significantly across languages, with the ANOVA expected to return p < 0.05
3. Cantonese classics maintain steadily high engagement, with comment threads on legacy bands still growing
4. K-pop songs show fast-growing comment activity driven by fandom culture

### 8.1 Operational Recommendations

1. Content operations: recommend more high-quality Chinese-language tracks to improve retention
2. Internationalisation: run themed campaigns targeting Japanese and Korean music listeners
3. Community: build on the platform's comment culture to strengthen social features
4. Personalisation: incorporate language preference into the recommendation model
5. Licensing: prioritise investment in languages with strong comment activity

### 8.2 Limitations

1. The collection window is limited, so results may not reflect current behaviour
2. Language labels come from playlist metadata rather than per-song detection, so mislabeling is possible
3. Release date, artist popularity and other confounders are not controlled for
4. Comment volume is partly driven by platform recommendation algorithms rather than user preference alone
5. In the regression, hot_comments is a component of comment_count, which risks information leakage; language alone should be evaluated as a separate model

## 9. Environment

Python 3.8+, Hadoop 3.x (HDFS), Spark 3.x, 8 GB RAM or more.

## 10. About

- Project: comment volume and song language in NetEase Cloud Music
- Theme: user behaviour analysis on music platforms
- Data source: collected from the NetEase Cloud Music platform
