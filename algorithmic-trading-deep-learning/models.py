import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import StandardScaler

class TimeSeriesDataset(Dataset):
    """
    Custom PyTorch Dataset for windowed time-series return forecasting.
    """
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.float32)
        
    def __len__(self):
        return len(self.X)
        
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


class LSTMModel(nn.Module):
    """
    LSTM Recurrent Neural Network for predicting asset prices/returns.
    """
    def __init__(self, input_dim, hidden_dim, num_layers=2, output_dim=1, dropout=0.2):
        super(LSTMModel, self).__init__()
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # LSTM Layer
        self.lstm = nn.LSTM(
            input_dim, 
            hidden_dim, 
            num_layers, 
            batch_first=True, 
            dropout=dropout
        )
        
        # Fully Connected output layer
        self.fc = nn.Linear(hidden_dim, output_dim)
        
    def forward(self, x):
        # Initialize hidden state and cell state with zeros
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_dim).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_dim).to(x.device)
        
        # Forward propagate LSTM
        out, _ = self.lstm(x, (h0, c0))
        
        # Decode the hidden state of the last time step
        out = self.fc(out[:, -1, :])
        return out.squeeze(-1)


def prepare_sequences(data, sequence_length=10):
    """
    Converts 1D price/return series into features (rolling windows) and targets.
    """
    X, y = [], []
    for i in range(len(data) - sequence_length):
        X.append(data[i:(i + sequence_length)])
        y.append(data[i + sequence_length])
    return np.array(X), np.array(y)


def train_lstm(train_data, sequence_length=10, epochs=30, batch_size=32, lr=0.001, hidden_dim=64):
    """
    Prepares data, initializes model, and runs the PyTorch training loop.
    """
    # Scale returns
    scaler = StandardScaler()
    scaled_train = scaler.fit_transform(train_data.reshape(-1, 1)).flatten()
    
    # Prepare sequence windows
    X_train, y_train = prepare_sequences(scaled_train, sequence_length)
    
    # Reshape X for LSTM input: [batch_size, sequence_length, features=1]
    X_train = np.expand_dims(X_train, axis=-1)
    
    dataset = TimeSeriesDataset(X_train, y_train)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    # Model instantiation
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = LSTMModel(input_dim=1, hidden_dim=hidden_dim).to(device)
    
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    
    model.train()
    for epoch in range(epochs):
        epoch_loss = 0.0
        for batch_x, batch_y in loader:
            batch_x, batch_y = batch_x.to(device), batch_y.to(device)
            
            optimizer.zero_grad()
            predictions = model(batch_x)
            loss = criterion(predictions, batch_y)
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item() * batch_x.size(0)
            
        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"Epoch {epoch+1:02d}/{epochs:02d} | Train MSE Loss: {epoch_loss / len(dataset):.5f}")
            
    return model, scaler


def predict_lstm(model, data, scaler, sequence_length=10):
    """
    Generates return predictions using the trained LSTM model.
    """
    model.eval()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Standardize data
    scaled_data = scaler.transform(data.reshape(-1, 1)).flatten()
    
    X, _ = prepare_sequences(scaled_data, sequence_length)
    X = np.expand_dims(X, axis=-1)
    
    X_tensor = torch.tensor(X, dtype=torch.float32).to(device)
    
    with torch.no_grad():
        preds = model(X_tensor).cpu().numpy()
        
    # Inverse transform to return to actual return scale
    unscaled_preds = scaler.inverse_transform(preds.reshape(-1, 1)).flatten()
    return unscaled_preds
