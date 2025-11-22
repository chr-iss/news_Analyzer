import pandas as pd
import numpy as np
from textblob import TextBlob


class DataAnalyzer:
    def __init__(self, df):
        self.df = df

    def clean_data(self):
        """Clean and prepare the data"""
        # Handle missing values
        self.df = self.df.fillna(0)

        # Ensure numeric columns
        numeric_cols = ['article_count', 'avg_sentiment', 'source_count', 'top_topic_freq']
        for col in numeric_cols:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

        # Sort by date
        self.df['date'] = pd.to_datetime(self.df['date'])
        self.df = self.df.sort_values('date')

        return self.df

    def analyze_selected_indicators(self, selected_indicators):
        """Analyze only selected indicators"""
        analysis_results = {}

        for indicator in selected_indicators:
            if indicator in self.df.columns:
                analysis_results[indicator] = {
                    'mean': self.df[indicator].mean(),
                    'std': self.df[indicator].std(),
                    'min': self.df[indicator].min(),
                    'max': self.df[indicator].max(),
                    'trend': self._calculate_trend(self.df[indicator])
                }

        return analysis_results

    def _calculate_trend(self, series):
        """Calculate simple linear trend"""
        if len(series) > 1:
            x = np.arange(len(series))
            slope = np.polyfit(x, series, 1)[0]
            return slope
        return 0