# my_project/modeling/models/base_model.py
import abc

class BaseModel(abc.ABC):
    """
    Abstract base class for all models.
    Models must implement fit, predict, save, load.
    They may also implement required capabilities.
    """
    def __init__(self, config, logger=None, **hyperparams):
        self.config = config
        self.logger = logger
        self.hyperparams = hyperparams

    @abc.abstractmethod
    def fit(self, X, y):
        pass

    @abc.abstractmethod
    def predict(self, X):
        pass

    @abc.abstractmethod
    def save(self, path):
        pass

    @abc.abstractmethod
    def load(self, path):
        pass

    def get_capabilities(self):
        """
        Return a dictionary describing this model's requirements:
        {
            "requires_sequences": bool,
            "requires_scaling": bool,
            "requires_stationarity": bool,
            ...
        }
        """
        return {}

