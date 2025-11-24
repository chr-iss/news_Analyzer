import pandas as pd
import json
import sqlite3
import xml.etree.ElementTree as ET
from datetime import datetime


class FileManager:
    @staticmethod
    def save_csv(df, filename, articles_df=None):
        """Save data in CSV format"""
        if articles_df is not None and not articles_df.empty:
            # Save articles to separate file or combined
            if 'articles' in filename.lower():
                articles_df.to_csv(filename, index=False)
            else:
                # Save both indicators and articles
                base_name = filename.replace('.csv', '')
                df.to_csv(f"{base_name}_indicators.csv", index=False)
                articles_df.to_csv(f"{base_name}_articles.csv", index=False)
        else:
            df.to_csv(filename, index=False)

    @staticmethod
    def save_excel(df, filename, articles_df=None):
        """Save data in Excel format with multiple sheets"""
        with pd.ExcelWriter(filename) as writer:
            df.to_excel(writer, sheet_name='Indicators', index=False)

            if articles_df is not None and not articles_df.empty:
                articles_df.to_excel(writer, sheet_name='Articles', index=False)

            # Add summary sheet
            df.describe().to_excel(writer, sheet_name='Summary')

    @staticmethod
    def save_json(df, filename, articles_df=None):
        """Save data in JSON format with articles"""
        data = {
            "metadata": {
                "export_date": datetime.now().isoformat(),
                "total_days": len(df),
                "total_articles": len(articles_df) if articles_df is not None else 0,
                "date_range": {
                    "start": df['date'].min() if 'date' in df.columns else "",
                    "end": df['date'].max() if 'date' in df.columns else ""
                }
            },
            "daily_indicators": df.to_dict('records'),
            "articles": articles_df.to_dict('records') if articles_df is not None else []
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def save_xml(df, filename, articles_df=None):
        """Save data in XML format"""
        root = ET.Element("NewsData")

        # Add metadata
        metadata = ET.SubElement(root, "Metadata")
        export_date = ET.SubElement(metadata, "ExportDate")
        export_date.text = datetime.now().isoformat()
        total_articles = ET.SubElement(metadata, "TotalArticles")
        total_articles.text = str(len(articles_df) if articles_df is not None else 0)

        # Add daily indicators
        indicators_elem = ET.SubElement(root, "DailyIndicators")
        for _, row in df.iterrows():
            day_elem = ET.SubElement(indicators_elem, "Day")
            for col in df.columns:
                child = ET.SubElement(day_elem, col)
                child.text = str(row[col])

        # Add articles
        if articles_df is not None and not articles_df.empty:
            articles_elem = ET.SubElement(root, "Articles")
            for _, article in articles_df.iterrows():
                article_elem = ET.SubElement(articles_elem, "Article")
                for col in articles_df.columns:
                    child = ET.SubElement(article_elem, col)
                    child.text = str(article[col]) if pd.notna(article[col]) else ""

        tree = ET.ElementTree(root)
        tree.write(filename, encoding='utf-8', xml_declaration=True)

    @staticmethod
    def save_sql(df, filename, articles_df=None):
        """Save data in SQLite database"""
        conn = sqlite3.connect(filename)

        # Save indicators
        df.to_sql('news_indicators', conn, if_exists='replace', index=False)

        # Save articles if available
        if articles_df is not None and not articles_df.empty:
            articles_df.to_sql('news_articles', conn, if_exists='replace', index=False)

        # Create a view that joins both tables
        conn.execute('''
                     CREATE VIEW IF NOT EXISTS news_overview AS
                     SELECT i.*, a.title, a.author, a.source, a.publishedAt
                     FROM news_indicators i
                              LEFT JOIN news_articles a ON i.date = a.date
                     ''')

        conn.commit()
        conn.close()