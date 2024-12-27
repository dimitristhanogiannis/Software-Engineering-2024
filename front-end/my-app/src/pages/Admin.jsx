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
      const response = await axios.get('/admin/healthcheck');
      setHealthStatus(response.data.status);
    } catch (error) {
      setHealthStatus('Failed');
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
                <Typography variant="subtitle2" color={healthStatus === 'OK' ? 'success.main' : 'error.main'}>
                  {healthStatus || 'Not Checked'}
                </Typography>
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
