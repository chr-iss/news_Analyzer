import matplotlib.pyplot as plt
import seaborn as sns


class DataVisualizer:
    def __init__(self, df):
        self.df = df
        plt.style.use('seaborn-v0_8')

    def create_time_series_plot(self, indicators):
        """Create time series plots for selected indicators"""
        fig, axes = plt.subplots(len(indicators), 1, figsize=(12, 3 * len(indicators)))

        if len(indicators) == 1:
            axes = [axes]

        for i, indicator in enumerate(indicators):
            axes[i].plot(self.df['date'], self.df[indicator], marker='o')
            axes[i].set_title(f'{indicator.replace("_", " ").title()} Over Time')
            axes[i].set_ylabel(indicator.replace('_', ' ').title())
            axes[i].tick_params(axis='x', rotation=45)

        plt.tight_layout()
        return fig

    def create_correlation_heatmap(self, indicators):
        """Create correlation heatmap for selected indicators"""
        numeric_data = self.df[indicators].select_dtypes(include=[np.number])
        corr_matrix = numeric_data.corr()

        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax)
        ax.set_title('Correlation Between Indicators')
        return fig

    def create_distribution_plots(self, indicators):
        """Create distribution plots for selected indicators"""
        fig, axes = plt.subplots(2, len(indicators), figsize=(4 * len(indicators), 8))

        for i, indicator in enumerate(indicators):
            # Histogram
            axes[0, i].hist(self.df[indicator], bins=15, alpha=0.7)
            axes[0, i].set_title(f'{indicator} Distribution')

            # Box plot
            axes[1, i].boxplot(self.df[indicator])
            axes[1, i].set_title(f'{indicator} Box Plot')

        plt.tight_layout()
        return fig