import React, { useState } from 'react';
import {
  Box,
  Container,
  Typography,
  TextField,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Dialog,
  Paper,
} from '@mui/material';
import axios from 'axios';

const DebtsPage = () => {
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [data, setData] = useState([]);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [selectedDebt, setSelectedDebt] = useState(null);
  const [totalAmount, setTotalAmount] = useState(0);

  const handleLoadData = async () => {
    try {
      const operatorID = 'AM'; // Replace with dynamic operator ID if needed
      const formattedDateFrom = new Date(dateFrom).toISOString().slice(0, 10).replace(/-/g, '');
      const formattedDateTo = new Date(dateTo).toISOString().slice(0, 10).replace(/-/g, '');

      const apiUrl = `http://147.102.131.103:9115/api/owedBy/${operatorID}/${formattedDateFrom}/${formattedDateTo}`;

      alert(`API Call: GET ${apiUrl}`);

      const response = await axios.get(apiUrl, {
        headers: {
          'X-OBSERVATORY-AUTH':
            'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3MzU0Nzc5Njl9.UJBHpTIXeNs2-zbA-bfYQfMKTg-MvPVI5L-YTF7wAwc', // Replace with the actual auth key
        },
      });

      if (response.status === 200) {
        const fetchedData = response.data.tOpList;

        const formattedData = fetchedData.map((entry, index) => ({
          id: index + 1, // Generate unique ID
          operator: entry.tollOpID,
          cost: entry.passesCost,
        }));

        setData(formattedData);

        const total = formattedData.reduce((acc, row) => acc + row.cost, 0);
        setTotalAmount(total);
      } else if (response.status === 204) {
        alert('No data found for the selected period.');
        setData([]);
        setTotalAmount(0);
      }
    } catch (error) {
      console.error('Error loading data:', error);
      if (error.response) {
        const { status, data } = error.response;
        switch (status) {
          case 400:
            alert(data.message || 'Invalid date format. Use YYYYMMDD.');
            break;
          case 401:
            alert(data.message || 'Unauthorized access.');
            break;
          case 404:
            alert(data.message || 'Operator not found.');
            break;
          case 500:
            alert(data.message || 'Internal server error.');
            break;
          default:
            alert('Unexpected error occurred.');
        }
      } else {
        alert('Network error. Please check your connection.');
      }
    }
  };

  const handleSettleDebt = (debt) => {
    setSelectedDebt(debt);
    setConfirmOpen(true);
  };

  const handleConfirmSettlement = async () => {
    try {
      const operatorID = 'AM'; // Replace with the tag operator's dynamic ID if needed
      const tollOperatorID = selectedDebt.operator; // The creditor operator ID
      const formattedDateFrom = new Date(dateFrom).toISOString().slice(0, 10).replace(/-/g, '');
      const formattedDateTo = new Date(dateTo).toISOString().slice(0, 10).replace(/-/g, '');
  
      // Construct the API URL
      const apiUrl = `http://147.102.131.103:9115/api/settledebts/${operatorID}/${tollOperatorID}/${formattedDateFrom}/${formattedDateTo}`;
      alert(`API Call: POST ${apiUrl}`);

      // Make the API call
      const response = await axios.post(apiUrl, {
        headers: {
          'X-OBSERVATORY-AUTH':
            'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJleHAiOjE3MzU0Nzc5Njl9.UJBHpTIXeNs2-zbA-bfYQfMKTg-MvPVI5L-YTF7wAwc', // Replace with the actual auth key
        },
      });
  
      if (response.status === 200) {
        alert('Debt successfully settled!');
  
        // Update the UI to remove the settled debt
        const updatedData = data.filter((d) => d.id !== selectedDebt.id);
        setData(updatedData);
        const updatedTotal = updatedData.reduce((acc, row) => acc + row.cost, 0);
        setTotalAmount(updatedTotal);
  
        setSelectedDebt(null);
        setConfirmOpen(false);
      } else if (response.status === 204) {
        alert('No debts were found to settle.');
        setConfirmOpen(false);
      }
    } catch (error) {
      console.error('Error settling debt:', error);
      if (error.response) {
        const { status, data } = error.response;
        switch (status) {
          case 400:
            alert(data.message || 'Invalid date format. Use YYYYMMDD.');
            break;
          case 401:
            alert(data.message || 'Unauthorized access.');
            break;
          case 404:
            alert(data.message || 'Operator not found.');
            break;
          case 500:
            alert(data.message || 'Internal server error.');
            break;
          default:
            alert('Unexpected error occurred.');
        }
      } else {
        alert('Network error. Please check your connection.');
      }
    }
  };

  const handleCloseDialog = () => {
    setConfirmOpen(false);
    setSelectedDebt(null);
  };

  return (
    <>
      <Container maxWidth="md">
        <Box mt={4} mb={2}>
          <Typography variant="h5" sx={{ fontWeight: 'bold', color: '#333' }}>
            Debts & Payments
          </Typography>
          <Typography variant="body1" sx={{ color: '#666' }}>
            View and settle toll debts.
          </Typography>
        </Box>

        <Box display="flex" alignItems="center" mt={2} mb={2} gap={2}>
          <TextField
            label="Date From"
            type="date"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <TextField
            label="Date To"
            type="date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <Button variant="contained" color="primary" onClick={handleLoadData}>
            Load Data
          </Button>
        </Box>

        <Paper elevation={3} sx={{ padding: '16px', backgroundColor: '#fff' }}>
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell
                    align="center"
                    sx={{ maxWidth: '150px', wordWrap: 'break-word', fontWeight: 'bold' }}
                  >
                    Operator
                  </TableCell>
                  <TableCell
                    align="center"
                    sx={{ maxWidth: '150px', wordWrap: 'break-word', fontWeight: 'bold' }}
                  >
                    Cost
                  </TableCell>
                  <TableCell
                    align="right"
                    sx={{ maxWidth: '100px', wordWrap: 'break-word', fontWeight: 'bold' }}
                  >
                    Action
                  </TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {data.map((row) => (
                  <TableRow key={row.id}>
                    <TableCell align="center">{row.operator}</TableCell>
                    <TableCell align="center">€{row.cost.toFixed(2)}</TableCell>
                    <TableCell align="right">
                      <Button
                        variant="contained"
                        color="primary"
                        size="small"
                        onClick={() => handleSettleDebt(row)}
                      >
                        Settle Debt
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Paper>

        <Box display="flex" justifyContent="flex-end" mt={2}>
          <Typography>Total: €{totalAmount.toFixed(2)}</Typography>
        </Box>

        <Dialog open={confirmOpen} onClose={handleCloseDialog}>
          <Box p={3}>
            <Typography variant="h6">Confirm Payment</Typography>
            <Typography>
              Pay €{selectedDebt ? selectedDebt.cost.toFixed(2) : 0} to{' '}
              {selectedDebt ? selectedDebt.operator : ''}?
            </Typography>
            <Box mt={2} display="flex" gap={1}>
              <Button onClick={handleConfirmSettlement} color="primary">
                Confirm
              </Button>
              <Button onClick={handleCloseDialog}>Cancel</Button>
            </Box>
          </Box>
        </Dialog>
      </Container>
    </>
  );
};

export default DebtsPage;
