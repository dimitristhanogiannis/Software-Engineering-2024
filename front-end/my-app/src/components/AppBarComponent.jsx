// src/components/AppBarComponent.jsx

import React from 'react';
import { AppBar, Toolbar, Button, Box, ButtonGroup } from '@mui/material';
import { useNavigate } from 'react-router-dom';

const AppBarComponent = () => {
  const navigate = useNavigate();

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

        {/* ButtonGroup instead of individual buttons */}
        <ButtonGroup variant="contained" color="primary" sx={{ display: 'flex' }}>
          <Button onClick={() => navigate('/')}>Home</Button>
          <Button onClick={() => navigate('/map')}>Map</Button>
          <Button onClick={() => navigate('/debts')}>Debts</Button>
        </ButtonGroup>
      </Toolbar>
    </AppBar>
  );
};

export default AppBarComponent;
