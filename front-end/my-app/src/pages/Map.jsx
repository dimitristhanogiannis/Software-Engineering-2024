import React, { useState, useEffect } from 'react';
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

// Import clustering
import MarkerClusterGroup from 'react-leaflet-cluster';

// Leaflet imports for icons
import { Icon } from 'leaflet';

// Custom Icon for single markers
const customIcon = new Icon({
  iconUrl: '/assets/marker.png', // Path to your local marker image
   iconSize: [33, 60],
});

const InteractiveMapPage = () => {
  // Filters
  const [filters, setFilters] = useState({
    fromDate: '',
    toDate: '',
    operator: ''
  });

  // Example station data
  const [stations, setStations] = useState([
    {
      id: 1,
      name: 'Station 1',
      position: { lat: 37.9838, lng: 23.7275 },
      details: 'Details about station 1'
    },
    {
      id: 2,
      name: 'Station 2',
      position: { lat: 37.9749, lng: 23.7355 },
      details: 'Details about station 2'
    }
  ]);

  // Markers shown on the map after filtering
  const [filteredMarkers, setFilteredMarkers] = useState(stations);

  // Which marker is selected or hovered over
  const [selectedMarker, setSelectedMarker] = useState(null);

  useEffect(() => {
    // Simple example: no actual filtering logic yet
    // but here is where you'd filter based on dates/operator
    setFilteredMarkers(stations);
  }, [filters, stations]);

  const handleApplyFilters = () => {
    // Update filtering logic here if needed
    setFilteredMarkers(stations);
  };

  const handleMarkerClick = (marker) => {
    setSelectedMarker(marker);
  };

  const handleStationClick = (station) => {
    setSelectedMarker(station);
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
          <Button variant="contained" onClick={handleApplyFilters}>
            Apply
          </Button>

          <Divider sx={{ marginTop: 2 }} />

          <Typography variant="h6" sx={{ marginTop: 2 }}>Stations</Typography>
          <List>
            {stations.map((station) => (
              <ListItem
                button
                key={station.id}
                onClick={() => handleStationClick(station)}
              >
                {station.name}
              </ListItem>
            ))}
          </List>
        </CardContent>
      </Card>

      {/* Map Container */}
      <Box sx={{ flexGrow: 1, height: '100%' }}>
        <MapContainer
          center={[37.9838, 23.7275]} // Athens, Greece
          zoom={12}
          style={{
            width: '100%',
            height: '100%',
          }}
        >
          {/* OpenStreetMap Tile Layer */}
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">
              OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {/* Marker Cluster Group with default icons */}
          <MarkerClusterGroup chunkedLoading>
            {filteredMarkers.map((marker) => (
              <Marker
                key={marker.id}
                position={marker.position}
                icon={customIcon}
                eventHandlers={{
                  click: () => handleMarkerClick(marker),
                  mouseover: (e) => {
                    // Open popup on hover
                    e.target.openPopup();
                  },
                  mouseout: (e) => {
                    // Close popup when not hovering
                    e.target.closePopup();
                  },
                }}
              >
                {selectedMarker && selectedMarker.id === marker.id ? (
                  <Popup>{marker.details}</Popup>
                ) : (
                  // Even if not selected, we can still show the popup on hover
                  <Popup>{marker.details}</Popup>
                )}
              </Marker>
            ))}
          </MarkerClusterGroup>
        </MapContainer>
      </Box>
    </Box>
  );
};

export default InteractiveMapPage;
