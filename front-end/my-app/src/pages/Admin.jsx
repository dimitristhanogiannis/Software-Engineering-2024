import React, { useState } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Typography,
  TextField,
  Alert,
  CircularProgress,
} from '@mui/material';
import axios from 'axios';

const Dashboard = () => {
  const [healthStatus, setHealthStatus] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [resetFeedback, setResetFeedback] = useState('');
  const [passFile, setPassFile] = useState(null);
  const [passesFeedback, setPassesFeedback] = useState('');

  const handleHealthCheck = async () => {
    try {
      setIsLoading(true);
  
      // Call the healthcheck API
      const response = await axios.get('http://147.102.131.103:9115/api/admin/healthcheck', {
        headers: {
          'X-OBSERVATORY-AUTH': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3MzU0Nzc5Njl9.UJBHpTIXeNs2-zbA-bfYQfMKTg-MvPVI5L-YTF7wAwc', // Replace with the actual auth key
        },
      });
  
      // Ensure the response has data
      if (response.data && response.data.status) {
        const { status, n_stations, n_tags, n_passes } = response.data;
  
        if (status === 'OK') {
          setHealthStatus(
            `Healthy: Stations - ${n_stations}, Tags - ${n_tags}, Passes - ${n_passes}`
          );
        } else {
          setHealthStatus('Health check failed: Database issue detected.');
        }
      } else {
        // Handle unexpected response structure
        setHealthStatus('Unexpected response structure from health check API.');
      }
    } catch (error) {
      // Handle HTTP errors
      if (error.response) {
        // Specific error responses from backend
        if (error.response.status === 401) {
          setHealthStatus('Unauthorized: Invalid or missing auth key.');
        } else if (error.response.data && error.response.data.message) {
          setHealthStatus(`Error: ${error.response.data.message}`);
        } else {
          setHealthStatus('Unexpected error response from backend.');
        }
      } else if (error.request) {
        // No response received
        setHealthStatus('No response from server. Please check the network or backend.');
      } else {
        // Other errors
        setHealthStatus(`Unexpected error: ${error.message}`);
      }
    } finally {
      setIsLoading(false);
    }
  };
  

  const handleResetStations = async () => {
    try {
      setIsLoading(true);
      const response = await axios.post('/admin/resetstations');
      setResetFeedback('Stations reset successful');
    } catch (error) {
      setResetFeedback('Error resetting stations');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetPasses = async () => {
    try {
      setIsLoading(true);
      const response = await axios.post('/admin/resetpasses');
      setResetFeedback('Passes reset successful');
    } catch (error) {
      setResetFeedback('Error resetting passes');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileUpload = async () => {
    if (!passFile) return;

    const formData = new FormData();
    formData.append('file', passFile);

    try {
      setIsLoading(true);
      const response = await axios.post('/admin/addpasses', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setPassesFeedback(`${response.data.newPassesCount} passes added.`);
    } catch (error) {
      setPassesFeedback('Error uploading passes');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Container maxWidth="lg">
      <Grid container spacing={2}>
        {/* System Health Card */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">System Health</Typography>
              <Typography variant="body2">Check database connectivity.</Typography>
            </CardContent>
            <CardActions>
              <Button
                variant="contained"
                color="primary"
                onClick={handleHealthCheck}
                disabled={isLoading}
              >
                Check Health
              </Button>
              {isLoading ? (
                <CircularProgress size={24} />
              ) : (
                <Alert
                  severity={healthStatus.startsWith('Healthy') ? 'success' : 'error'}
                  style={{ marginTop: '10px' }}
                >
                  {healthStatus || 'Not Checked'}
                </Alert>
              )}
            </CardActions>
          </Card>
        </Grid>

        {/* Data Reset Card */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">Data Reset</Typography>
              <Typography variant="body2">
                Reset stations or passes from the database.
              </Typography>
            </CardContent>
            <CardActions>
              <Button
                variant="contained"
                color="secondary"
                onClick={handleResetStations}
                disabled={isLoading}
              >
                Reset Stations
              </Button>
              <Button
                variant="contained"
                color="warning"
                onClick={handleResetPasses}
                disabled={isLoading}
              >
                Reset Passes
              </Button>
            </CardActions>
            {resetFeedback && (
              <Alert severity={resetFeedback.includes('Error') ? 'error' : 'success'}>
                {resetFeedback}
              </Alert>
            )}
          </Card>
        </Grid>

        {/* Add Passes Card */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">Add Passes</Typography>
              <Typography variant="body2">Upload CSV to add new pass data.</Typography>
              <TextField
                label="CSV File"
                variant="outlined"
                fullWidth
                type="file"
                onChange={(e) => setPassFile(e.target.files[0])}
              />
            </CardContent>
            <CardActions>
              <Button
                variant="contained"
                color="primary"
                onClick={handleFileUpload}
                disabled={isLoading}
              >
                Upload
              </Button>
            </CardActions>
            {passesFeedback && (
              <Alert severity={passesFeedback.includes('Error') ? 'error' : 'success'}>
                {passesFeedback}
              </Alert>
            )}
          </Card>
        </Grid>

        {/* User Management Card (Optional) */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">User Management</Typography>
              <Typography variant="body2">Manage system users.</Typography>
              {/* User management UI goes here */}
            </CardContent>
            <CardActions>
              <Button variant="contained" color="primary">
                Add New User
              </Button>
            </CardActions>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;
