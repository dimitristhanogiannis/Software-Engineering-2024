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
  Backdrop,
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
      const token = sessionStorage.getItem('authToken');
      if (!token) {
        throw new Error('No authentication token found. Please log in.');
      }

      const response = await axios.get('http://localhost:9115/api/admin/healthcheck', {
        headers: {
          'X-OBSERVATORY-AUTH': token,
        },
      });

      if (response.data && response.data.status === 'OK') {
        const { n_stations, n_tags, n_passes } = response.data;
        setHealthStatus(
          `Healthy: Stations - ${n_stations}, Tags - ${n_tags}, Passes - ${n_passes}`
        );
      } else {
        setHealthStatus('Health check failed: Database issue detected.');
      }
    } catch (error) {
      setHealthStatus('Error occurred during health check.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetStations = async () => {
    try {
      setIsLoading(true);
      const token = sessionStorage.getItem('authToken');
      if (!token) {
        throw new Error('No authentication token found. Please log in.');
      }

      const response = await axios.post(
        'http://localhost:9115/api/admin/resetstations',
        {},
        {
          headers: {
            'X-OBSERVATORY-AUTH': token,
          },
        }
      );

      if (response.data.status === 'OK') {
        setResetFeedback('Stations reset successful.');
      } else {
        setResetFeedback('Error occurred during reset.');
      }
    } catch (error) {
      setResetFeedback('Error occurred during reset.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetPasses = async () => {
    try {
      setIsLoading(true);
      const token = sessionStorage.getItem('authToken');
      if (!token) {
        throw new Error('No authentication token found. Please log in.');
      }

      const response = await axios.post(
        'http://localhost:9115/api/admin/resetpasses',
        {},
        {
          headers: {
            'X-OBSERVATORY-AUTH': token,
          },
        }
      );

      if (response.data.status === 'OK') {
        setResetFeedback('Passes reset successful.');
      } else {
        setResetFeedback('Error occurred during reset.');
      }
    } catch (error) {
      setResetFeedback('Error occurred during reset.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleAddPasses = async () => {
    if (!passFile) {
      setPassesFeedback('Please select a CSV file to upload.');
      return;
    }

    try {
      setIsLoading(true);
      const token = sessionStorage.getItem('authToken');
      if (!token) {
        throw new Error('No authentication token found. Please log in.');
      }

      const formData = new FormData();
      formData.append('file', passFile);

      const response = await axios.post(
        'http://localhost:9115/api/admin/addpasses',
        formData,
        {
          headers: {
            'X-OBSERVATORY-AUTH': token,
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      if (response.data.status === 'OK') {
        setPassesFeedback('Passes added successfully!');
      } else {
        setPassesFeedback('Error occurred while adding passes.');
      }
    } catch (error) {
      setPassesFeedback('Error occurred while adding passes.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Container maxWidth="lg">
      {/* Full-screen spinner */}
      <Backdrop open={isLoading} style={{ zIndex: 9999, color: '#fff' }}>
        <CircularProgress size={64} />
      </Backdrop>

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
              {!isLoading && healthStatus && (
                <Alert
                  severity={healthStatus.startsWith('Healthy') ? 'success' : 'error'}
                  style={{ marginTop: '10px' }}
                >
                  {healthStatus}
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
                inputProps={{
                  style: { textAlign: 'center' },
                }}
                onChange={(e) => setPassFile(e.target.files[0])}
              />
            </CardContent>
            <CardActions>
              <Button
                variant="contained"
                color="primary"
                onClick={handleAddPasses}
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
      </Grid>
    </Container>
  );
};

export default Dashboard;
