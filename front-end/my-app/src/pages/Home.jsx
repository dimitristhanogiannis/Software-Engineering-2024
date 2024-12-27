// src/pages/HomePage.jsx

import React, { useState } from 'react';
import { Container, Grid, Box, Typography, Paper, TextField, Button, CircularProgress, Alert, FormControlLabel, Checkbox, Link, Card } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import MapIcon from '@mui/icons-material/Map'; // Map icon
import AttachMoneyIcon from '@mui/icons-material/AttachMoney'; // Debts icon
import DashboardIcon from '@mui/icons-material/Dashboard'; // Dashboard icon for Admin

const HomePage = () => {
  const navigate = useNavigate();

  // Login state management
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userRole, setUserRole] = useState('');

  // Handle login
  const handleLogin = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');

    // Mock login logic (replace with actual validation)
    if ((username === 'admin' && password === 'admin') || (username === 'userA' && password === 'userA')) {
      setLoading(false);
      setIsLoggedIn(true);
      setUserRole(username === 'admin' ? 'Admin' : 'User');
    } else {
      setLoading(false);
      setError('Invalid username or password');
    }
  };

  // Function to handle card click and navigate to the corresponding page
  const handleCardClick = (path) => {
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

      {/* Outer Grid Container with padding */}
      <Grid container spacing={4} sx={{ padding: '0 16px' }}> {/* Padding added here */}
        {/* Column 1: Login Form (takes full height of column) */}
        <Grid item xs={12} md={5}>
          {!isLoggedIn ? (
            <Card sx={{ padding: 2, maxWidth: 400, margin: '0 auto' }}> {/* Added maxWidth for limiting size */}
              <Typography variant="h5" align="center" sx={{ marginBottom: 2 }}>
                Login
              </Typography>

              {/* Error Alert */}
              {error && (
                <Alert severity="error" sx={{ marginBottom: 2 }}>
                  {error}
                </Alert>
              )}

              {/* Login Form */}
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

                {/* Remember Me Checkbox */}
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={rememberMe}
                      onChange={(e) => setRememberMe(e.target.checked)}
                    />
                  }
                  label="Remember Me"
                  sx={{ marginBottom: 2 }}
                />

                {/* Login Button */}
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

              {/* Forgot Password Link (optional) */}
              <Box display="flex" justifyContent="flex-end">
                <Link href="#" variant="body2">
                  Forgot password?
                </Link>
              </Box>
            </Card>
          ) : (
            // After Login Success
            <Container sx={{ py: 4 }}>
              <Typography variant="h5" align="center" sx={{ marginBottom: 2, color: 'black', fontSize: '1.5rem' }}>
                Welcome {userRole}
              </Typography>
              <Typography variant="body1" align="center" sx={{ color: 'black' }}>
                You have successfully logged in!
              </Typography>
            </Container>
          )}
        </Grid>

        {/* Column 2: Cards Section (Map, Debts, Admin) */}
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
                    maxWidth: 300, /* Set max width to control size */
                    margin: '0 auto', /* Centering cards */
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
                    maxWidth: 300, /* Set max width to control size */
                    margin: '0 auto', /* Centering cards */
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

              {/* Admin Card - Only visible if the user is an Admin */}
              {userRole === 'Admin' && (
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
