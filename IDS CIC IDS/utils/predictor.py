import numpy as np


def predict(model, X):
    """
    Run prediction using the selected machine learning model.

    Parameters
    ----------
    model : object
        Trained Machine Learning model.

    X : numpy.ndarray
        Preprocessed and scaled dataset.

    Returns
    -------
    numpy.ndarray
        Predicted class labels.
    """

    try:
        predictions = model.predict(X)
        return np.asarray(predictions)

    except AttributeError:
        raise ValueError(
            "The selected model does not implement a predict() method."
        )

    except Exception as e:
        raise RuntimeError(
            f"Prediction failed: {e}"
        )