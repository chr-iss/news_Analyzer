import requests
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from textblob import TextBlob
import re

load_dotenv()


class NewsDownloader:
    def __init__(self):
        self.api_key = os.getenv('NEWS_API_KEY')
        if not self.api_key:
            print("⚠️  WARNING: NEWS_API_KEY not found in .env file")
            print("Please create a .env file with: NEWS_API_KEY=your_api_key_here")
        self.base_url = "https://newsapi.org/v2/everything"

    def get_news_data(self, query="technology", days=7):
        """Download news data for specified period"""
        print(f"📥 Downloading news data for '{query}' over {days} days...")

        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        all_articles = []
        current_date = start_date

        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            print(f"📅 Fetching data for {date_str}...")
            articles = self._fetch_daily_articles(query, date_str)
            all_articles.extend(articles)
            current_date += timedelta(days=1)

        print(f"✅ Downloaded {len(all_articles)} total articles")
        return self._process_to_indicators(all_articles)

    def _fetch_daily_articles(self, query, date):
        """Fetch articles for a specific day"""
        params = {
            'q': query,
            'from': date,
            'to': date,
            'sortBy': 'popularity',
            'apiKey': self.api_key,
            'pageSize': 10
        }

        try:
            response = requests.get(self.base_url, params=params)
            if response.status_code == 200:
                data = response.json()
                articles = data.get('articles', [])
                print(f"   📰 Found {len(articles)} articles for {date}")
                return articles
            else:
                print(f"   ❌ API Error for {date}: {response.status_code}")
                return []
        except Exception as e:
            print(f"   ❌ Network error for {date}: {e}")
            return []

    def _calculate_sentiment(self, text):
        """Calculate sentiment score using TextBlob"""
        if not text:
            return 0
        try:
            analysis = TextBlob(str(text))
            return analysis.sentiment.polarity
        except:
            return 0

    def _extract_topics(self, text):
        """Extract simple topics from text"""
        if not text:
            return []

        text_lower = str(text).lower()
        common_topics = [
            'technology', 'ai', 'artificial intelligence', 'apple', 'google', 'microsoft',
            'facebook', 'twitter', 'tesla', 'space', 'science', 'health', 'climate',
            'politics', 'economy', 'business', 'finance', 'crypto', 'bitcoin'
        ]

        found_topics = []
        for topic in common_topics:
            if topic in text_lower:
                found_topics.append(topic)

        return found_topics

    def _calculate_engagement_score(self, title):
        """Calculate simple engagement score based on title characteristics"""
        if not title:
            return 0

        title_text = str(title)
        score = 0

        length = len(title_text)
        if 50 <= length <= 70:
            score += 2
        elif 30 <= length <= 100:
            score += 1

        if '?' in title_text:
            score += 1

        if any(char.isdigit() for char in title_text):
            score += 1

        emotional_words = ['shocking', 'amazing', 'incredible', 'breaking', 'exclusive']
        if any(word in title_text.lower() for word in emotional_words):
            score += 1

        return min(score, 5)

    def _process_to_indicators(self, articles):
        """Convert raw articles to our 5 indicators and store article details"""
        daily_data = {}
        self.raw_articles_data = []  # Store all article details

        for article in articles:
            if not article.get('publishedAt'):
                continue

            date = article['publishedAt'][:10]

            # Store raw article details
            article_details = {
                'date': date,
                'title': article.get('title', ''),
                'author': article.get('author', 'Unknown'),
                'source': article.get('source', {}).get('name', 'Unknown'),
                'description': article.get('description', ''),
                'url': article.get('url', ''),
                'urlToImage': article.get('urlToImage', ''),
                'publishedAt': article.get('publishedAt', ''),
                'content': article.get('content', '')[:500] if article.get('content') else ''  # First 500 chars
            }
            self.raw_articles_data.append(article_details)

            if date not in daily_data:
                daily_data[date] = {
                    'date': date,
                    'article_count': 0,
                    'sentiments': [],
                    'sources': set(),
                    'topics': {},
                    'engagement_scores': []
                }

            # 1. Article Count
            daily_data[date]['article_count'] += 1

            # 2. Sentiment
            sentiment = self._calculate_sentiment(article.get('title', ''))
            daily_data[date]['sentiments'].append(sentiment)

            # 3. Source Diversity
            source_name = article.get('source', {}).get('name', 'Unknown')
            daily_data[date]['sources'].add(source_name)

            # 4. Topic Frequency
            topics = self._extract_topics(article.get('title', ''))
            for topic in topics:
                daily_data[date]['topics'][topic] = daily_data[date]['topics'].get(topic, 0) + 1

            # 5. Engagement Score
            engagement = self._calculate_engagement_score(article.get('title', ''))
            daily_data[date]['engagement_scores'].append(engagement)

        return self._create_final_dataframe(daily_data)

    def _create_final_dataframe(self, daily_data):
        """Create final DataFrame from processed data"""
        rows = []

        for date, data in daily_data.items():
            avg_sentiment = sum(data['sentiments']) / len(data['sentiments']) if data['sentiments'] else 0
            source_count = len(data['sources'])
            avg_engagement = sum(data['engagement_scores']) / len(data['engagement_scores']) if data[
                'engagement_scores'] else 0

            top_topic = max(data['topics'].items(), key=lambda x: x[1]) if data['topics'] else ('none', 0)
            top_topic_freq = top_topic[1]

            rows.append({
                'date': date,
                'article_count': data['article_count'],
                'avg_sentiment': round(avg_sentiment, 3),
                'source_count': source_count,
                'top_topic': top_topic[0],
                'top_topic_freq': top_topic_freq,
                'engagement_score': round(avg_engagement, 2)
            })

        df = pd.DataFrame(rows)
        print(f"📊 Processed {len(df)} days of indicator data")
        print(f"📰 Stored {len(self.raw_articles_data)} individual articles")
        return df

    def get_raw_articles_data(self):
        """Get the raw article details for saving"""
        return pd.DataFrame(self.raw_articles_data) if hasattr(self, 'raw_articles_data') else pd.DataFrame()