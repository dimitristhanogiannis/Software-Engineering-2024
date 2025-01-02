import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Typography,
  Paper,
  TextField,
  Button,
  CircularProgress,
  Alert,
  Card,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import MapIcon from '@mui/icons-material/Map';
import AttachMoneyIcon from '@mui/icons-material/AttachMoney';
import axios from 'axios';

const HomePage = () => {
  const navigate = useNavigate();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    // Check if a token exists in sessionStorage
    const token = sessionStorage.getItem('authToken');
    if (token) {
      setIsLoggedIn(true);
    }
  }, []);

  const opId = sessionStorage.getItem('OpID');

  const fetchOperatorByUsername = async (username) => {
    try {
      const token = sessionStorage.getItem('authToken');
      const response = await axios.get(`http://localhost:9115/api/operatorID/${username}`, {
        headers: {
          'X-OBSERVATORY-AUTH': token, // Use the dynamically retrieved token
        },
      
      });
      let { OpID } = response.data;
  
      // Check if the username starts with 'admin' and set OpID to 'admin' if true
      if (username.toLowerCase().startsWith('admin')) {
        OpID = 'admin';
      }
  
      sessionStorage.setItem('OpID', OpID); // Save OpID to sessionStorage
      sessionStorage.setItem('username', username); // Save OpID to sessionStorage

      console.log('OpID fetched and saved:', OpID);
    } catch (error) {
      console.error('Error fetching OpID:', error);
      setError('Failed to fetch operator details.');
    }
  };

  const handleLogin = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');

    const loginData = {
      username,
      password,
    };

    try {
      const response = await axios.post(
        'http://localhost:9115/api/login',
        new URLSearchParams(loginData),
        {
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        }
      );

      if (response.status === 200) {
        setLoading(false);
        setIsLoggedIn(true);

        // Save token in sessionStorage
        const { token } = response.data;
        sessionStorage.setItem('authToken', token);

        // Fetch OpID and save it to sessionStorage
        await fetchOperatorByUsername(username);
      }
    } catch (err) {
      setLoading(false);

      if (err.response) {
        setError(err.response.data.message || 'Invalid credentials');
      } else {
        setError('Something went wrong. Please try again.');
      }
    }
  };


  const handleCardClick = (path) => {
    const token = sessionStorage.getItem('authToken');
    if (!token) {
      setError('Please log in to access this page.');
      return;
    }
    navigate(path);
  };

  return (
    <>
      <Container sx={{ py: 4 }}>
        <Typography variant="h3" gutterBottom sx={{ color: 'black' }}>
          Streamlined Toll Operations & Analytics
        </Typography>
        <Typography variant="subtitle1" gutterBottom sx={{ color: 'gray' }}>
          View, settle, and analyze toll data from various perspectives.
        </Typography>
      </Container>

      <Grid container spacing={4} sx={{ padding: '0 16px' }}>
        <Grid item xs={12} md={5}>
          {!isLoggedIn ? (
            <Card sx={{ padding: 2, maxWidth: 400, margin: '0 auto' }}>
              <Typography variant="h5" align="center" sx={{ marginBottom: 2 }}>
                Login
              </Typography>

              {error && (
                <Alert severity="error" sx={{ marginBottom: 2 }}>
                  {error}
                </Alert>
              )}

              <form onSubmit={handleLogin}>
                <TextField
                  label="Username"
                  variant="outlined"
                  fullWidth
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  sx={{ marginBottom: 2 }}
                />
                <TextField
                  label="Password"
                  type="password"
                  variant="outlined"
                  fullWidth
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  sx={{ marginBottom: 2 }}
                />

                <Button
                  type="submit"
                  variant="contained"
                  fullWidth
                  color="primary"
                  disabled={loading}
                  sx={{ marginBottom: 2 }}
                >
                  {loading ? <CircularProgress size={24} /> : 'Login'}
                </Button>
              </form>
            </Card>
          ) : (
            <Container sx={{ py: 4 }}>
              <Typography
                variant="h5"
                align="center"
                sx={{ marginBottom: 2, color: 'black', fontSize: '1.5rem' }}
              >
                Welcome!
              </Typography>
              <Typography variant="body1" align="center" sx={{ color: 'black' }}>
                You have successfully logged in!
              </Typography>

            </Container>
          )}
        </Grid>

        <Grid item xs={12} md={7}>
          <Container sx={{ py: 4 }}>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6}>
                <Paper
                  sx={{
                    padding: 2,
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    maxWidth: 300,
                    margin: '0 auto',
                  }}
                  onClick={() => handleCardClick('/map')}
                >
                  <MapIcon sx={{ fontSize: 50, color: 'primary.main', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'black' }}>
                    Map
                  </Typography>
                  <Typography variant="body2" paragraph sx={{ color: 'gray' }}>
                    Visualize toll data on a map, and explore regions and toll roads.
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Paper
                  sx={{
                    padding: 2,
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    maxWidth: 300,
                    margin: '0 auto',
                  }}
                  onClick={() => handleCardClick('/debts')}
                >
                  <AttachMoneyIcon sx={{ fontSize: 50, color: 'primary.main', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'black' }}>
                    Debts
                  </Typography>
                  <Typography variant="body2" paragraph sx={{ color: 'gray' }}>
                    View and settle outstanding debts related to toll usage.
                  </Typography>
                </Paper>
              </Grid>

      
              {/* Admin Card - Only visible if the OpID is 'admin' */}
              {opId === 'admin' && (
                <Grid item xs={12} sm={6}>
                  <Paper
                    sx={{
                      padding: 2,
                      cursor: 'pointer',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      maxWidth: 300, /* Set max width to control size */
                      margin: '0 auto', /* Centering cards */
                    }}
                    onClick={() => handleCardClick('/admin')}
                  >
                    <DashboardIcon sx={{ fontSize: 50, color: 'primary.main', mb: 2 }} />
                    <Typography variant="h6" sx={{ color: 'black' }}>
                      Admin Dashboard
                    </Typography>
                    <Typography variant="body2" paragraph sx={{ color: 'gray' }}>
                      Manage the system, users, and settings.
                    </Typography>
                  </Paper>
                </Grid>
              )}

            </Grid>
          </Container>
        </Grid>
      </Grid>
    </>
  );
};

export default HomePage;
