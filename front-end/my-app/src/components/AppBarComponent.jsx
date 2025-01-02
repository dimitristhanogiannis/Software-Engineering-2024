// src/components/AppBarComponent.jsx

import React, { useState, useEffect } from 'react';
import { AppBar, Toolbar, Button, Box, ButtonGroup } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const AppBarComponent = () => {
  const navigate = useNavigate();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const isAdmin = sessionStorage.getItem('OpID') === 'admin'; // Check if the logged-in user is admin


  useEffect(() => {
    // Check if the auth token exists to determine login status
    const token = sessionStorage.getItem('authToken');
    setIsLoggedIn(!!token);
  }, []);

  const handleLogout = async () => {
    try {
      // Retrieve the token from sessionStorage
      const token = sessionStorage.getItem('authToken');

      if (!token) {
        alert('No authentication token found. Please log in.');
        return;
      }

      // Alert the user about the API call
      alert('Calling API: http://147.102.131.34:9115/api/logout');

      // Make the API call to the logout endpoint
      const response = await axios.post(
        'http://147.102.131.34:9115/api/logout',
        {}, // Send an empty object as the POST body
        {
          headers: {
            'X-OBSERVATORY-AUTH': token,
          },
        }
      );

      // Handle successful logout
      if (response.status === 200) {
        alert('Successfully logged out.');
        sessionStorage.removeItem('authToken');
        sessionStorage.removeItem('OpID');
        setIsLoggedIn(false);
        navigate('/');
      }
    } catch (err) {
      // Handle errors
      if (err.response) {
        alert(`Logout failed: ${err.response.data.message || 'Unknown error'}`);
      } else {
        alert('An error occurred. Please try again.');
      }
      console.error(err);
    }
  };

  const handleLoginRedirect = () => {
    navigate('/');
  };

  return (
    <AppBar position="static" sx={{ backgroundColor: 'transparent', boxShadow: 'none' }}>
      <Toolbar sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {/* Logo that redirects to the home page */}
        <Box 
          component="img" 
          src="logo.png" 
          alt="Logo" 
          sx={{ height: 80, cursor: 'pointer' }}
          onClick={() => navigate('/')}
        />

        {/* Navigation Buttons */}
        <ButtonGroup variant="contained" color="primary" sx={{ display: 'flex' }}>
          <Button onClick={() => navigate('/')}>Home</Button>
          <Button onClick={() => navigate('/map')}>Map</Button>
          <Button onClick={() => navigate('/debts')}>Debts</Button>
          {isAdmin && (
          <Button onClick={() => navigate('/admin')}>Admin</Button>
          )}
        </ButtonGroup>

        {/* Login/Logout Button */}
        {isLoggedIn ? (
          <Button variant="outlined" color="secondary" onClick={handleLogout}>
            Logout
          </Button>
        ) : (
          <Button variant="outlined" color="primary" onClick={handleLoginRedirect}>
            Login
          </Button>
        )}
      </Toolbar>
    </AppBar>
  );
};

export default AppBarComponent;
