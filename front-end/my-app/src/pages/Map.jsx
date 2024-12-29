import React, { useState } from 'react';
import axios from 'axios';
import {
  Card,
  CardContent,
  TextField,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Divider,
  List,
  ListItem,
  Box,
  Typography
} from '@mui/material';

import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css'; // Ensure Leaflet's default styles
import MarkerClusterGroup from 'react-leaflet-cluster';
import { Icon } from 'leaflet';

// Icons for owned and external tolls
const ownedTollIcon = new Icon({
  iconUrl: '/assets/mytollMarker.png', // Replace with actual path
  iconSize: [33, 60],
});

const externalTollIcon = new Icon({
  iconUrl: '/assets/otherMarker.png', // Replace with actual path
  iconSize: [33, 60],
});

const InteractiveMapPage = () => {
  const [filters, setFilters] = useState({
    fromDate: '',
    toDate: '',
    operator: 'operator1', // Default operator, adjust based on session state
  });

  const [stations, setStations] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleApplyFilters = async () => {
    const { fromDate, toDate, operator } = filters;

    if (!fromDate || !toDate || !operator) {
      alert('Please select a date range and operator.');
      return;
    }

    setLoading(true);

    try {
      const response = await axios.get(
        `/operatorPassSummary/${operator}/${fromDate}/${toDate}`
      );

      const data = response.data;

      if (data.tollStations) {
        // Parse response to map stations
        const mappedStations = data.tollStations.map((station, index) => ({
          id: index,
          name: station.stationName,
          position: { lat: station.lat, lng: station.long },
          isOwned: station.stationOperator === operator,
          details: `
            Operator: ${station.stationOperator}
            Passes: ${station.nPasses}
            Charges: €${station.totalPassCharge.toFixed(2)}
          `,
          icon: station.stationOperator === operator ? ownedTollIcon : externalTollIcon,
        }));

        setStations(mappedStations);
      } else {
        alert('No data available for the selected filters.');
        setStations([]);
      }
    } catch (error) {
      console.error(error);
      alert('Error loading data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleMarkerClick = (marker) => {
    alert(`You clicked on ${marker.name}`);
  };

  return (
    <Box sx={{ display: 'flex', height: '100%' }}>
      {/* Filters Card */}
      <Card sx={{ width: 300, flexShrink: 0, marginRight: 2 }}>
        <CardContent>
          <Typography variant="h6">Filters</Typography>
          <TextField
            label="From Date"
            type="date"
            value={filters.fromDate}
            onChange={(e) => setFilters({ ...filters, fromDate: e.target.value })}
            fullWidth
            sx={{ marginBottom: 2 }}
            InputLabelProps={{
              shrink: true,
            }}
          />
          <TextField
            label="To Date"
            type="date"
            value={filters.toDate}
            onChange={(e) => setFilters({ ...filters, toDate: e.target.value })}
            fullWidth
            sx={{ marginBottom: 2 }}
            InputLabelProps={{
              shrink: true,
            }}
          />
          <FormControl fullWidth sx={{ marginBottom: 2 }}>
            <InputLabel>Operator</InputLabel>
            <Select
              value={filters.operator}
              onChange={(e) => setFilters({ ...filters, operator: e.target.value })}
              label="Operator"
            >
              <MenuItem value="operator1">Operator 1</MenuItem>
              <MenuItem value="operator2">Operator 2</MenuItem>
            </Select>
          </FormControl>
          <Button
            variant="contained"
            onClick={handleApplyFilters}
            disabled={loading}
          >
            {loading ? 'Loading...' : 'Load Data'}
          </Button>
        </CardContent>
      </Card>

      {/* Map Container */}
      <Box sx={{ flexGrow: 1, height: '100%' }}>
        <MapContainer
          center={[37.9838, 23.7275]} // Athens, Greece
          zoom={10}
          style={{
            width: '100%',
            height: '100%',
          }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">
              OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <MarkerClusterGroup chunkedLoading>
            {stations.map((station) => (
              <Marker
                key={station.id}
                position={station.position}
                icon={station.icon}
                eventHandlers={{
                  click: () => handleMarkerClick(station),
                }}
              >
                <Popup>
                  <Typography variant="body1">
                    <strong>{station.name}</strong>
                  </Typography>
                  <Typography variant="body2">{station.details}</Typography>
                </Popup>
              </Marker>
            ))}
          </MarkerClusterGroup>
        </MapContainer>
      </Box>
    </Box>
  );
};

export default InteractiveMapPage;
