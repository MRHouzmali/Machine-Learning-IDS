import numpy as np
import pandas as pd


def prepare_data(df, features):
    """
    Prepare the uploaded dataset before prediction.

    Parameters
    ----------
    df : pandas.DataFrame
        Uploaded CSV file.

    features : list
        Feature names used during model training.

    Returns
    -------
    pandas.DataFrame
        Cleaned dataset ready for scaling.
    """

    # Create a copy to avoid modifying the original dataframe
    data = df.copy()

    # ==========================================
    # Keep only the features used during training
    # ==========================================
    data = data.reindex(columns=features, fill_value=0)

    # ==========================================
    # Replace infinite values
    # ==========================================
    data.replace([np.inf, -np.inf], np.nan, inplace=True)

    # ==========================================
    # Replace missing values
    # ==========================================
    data.fillna(0, inplace=True)

    # ==========================================
    # Convert all columns to numeric
    # ==========================================
    for col in data.columns:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    # Replace NaN generated during conversion
    data.fillna(0, inplace=True)

    # ==========================================
    # Clip extremely large values
    # ==========================================
    data = data.clip(-1e10, 1e10)

    return data