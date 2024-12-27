import React, { useState } from 'react';
import { Box, Container, Typography, Tabs, Tab, TextField, Button, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Checkbox, Dialog } from '@mui/material';



const DebtsPage = () => {
  // ... (keeping all the state declarations and handler functions unchanged)
  const [currentTab, setCurrentTab] = useState(0);
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [data, setData] = useState([]);
  const [selectedRows, setSelectedRows] = useState([]);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [totalAmount, setTotalAmount] = useState(0);

  // ... (keeping all the handler functions unchanged)
  const handleTabChange = (event, newValue) => {
    setCurrentTab(newValue);
    setData([]);
  };

  const handleDateChange = (event) => {
    if (event.target.name === 'from') {
      setDateFrom(event.target.value);
    } else {
      setDateTo(event.target.value);
    }
  };

  const handleLoadData = () => {
    const mockData = [
      { id: 1, operator: 'OperatorA', passes: 47, cost: 240.00 },
      { id: 2, operator: 'OperatorB', passes: 10, cost: 100.00 },
    ];
    setData(mockData);
  };

  const handleCheckboxChange = (event, id) => {
    const newSelectedRows = event.target.checked
      ? [...selectedRows, id]
      : selectedRows.filter((rowId) => rowId !== id);
    setSelectedRows(newSelectedRows);

    const total = newSelectedRows.reduce((acc, rowId) => {
      const debt = data.find((d) => d.id === rowId);
      return acc + debt.cost;
    }, 0);
    setTotalAmount(total);
  };

  const handleSelectAllChange = (event) => {
    if (event.target.checked) {
      const allIds = data.map((d) => d.id);
      setSelectedRows(allIds);
      const total = allIds.reduce((acc, id) => {
        const debt = data.find((d) => d.id === id);
        return acc + debt.cost;
      }, 0);
      setTotalAmount(total);
    } else {
      setSelectedRows([]);
      setTotalAmount(0);
    }
  };

  const handleSettleDebts = () => {
    setConfirmOpen(true);
  };

  const handleConfirmSettlement = () => {
    setConfirmOpen(false);
    setSelectedRows([]);
    setTotalAmount(0);
    alert('Debts settled successfully!');
  };

  const handleCloseDialog = () => {
    setConfirmOpen(false);
  };

  return (
    <Container maxWidth="md">
      {/* Title Section */}
      <Box mt={4} mb={2}>
        <Typography 
          variant="h5" 
          sx={{
            color: '#333',
            fontFamily: 'Arial, sans-serif',
            fontWeight: 'bold',
            textShadow: '1px 1px 2px rgba(0, 0, 0, 0.2)',
          }}
        >
          Debts & Payments
        </Typography>
        <Typography 
          variant="body1" 
          sx={{
            color: '#666',
            fontFamily: 'Arial, sans-serif',
            textShadow: '1px 1px 2px rgba(0, 0, 0, 0.1)',
          }}
        >
          View and settle toll debts
        </Typography>
      </Box>

      {/* Tabs Section */}
      <Tabs 
        value={currentTab} 
        onChange={handleTabChange} 
        sx={{ 
          backgroundColor: 'rgba(0, 0, 0, 0.05)', 
          borderRadius: '4px',
          marginBottom: '20px'
        }}
      >
        <Tab label="Owed To Me" sx={{ color: '#333' }} />
        <Tab label="Owed By Me" sx={{ color: '#333' }} />
      </Tabs>

      {/* Date Filters and Load Data */}
      <Box 
        display="flex" 
        gap={2}
        alignItems="center" 
        mt={2} 
        mb={3}
      >
        <TextField
          label="Date From"
          type="date"
          name="from"
          value={dateFrom}
          onChange={handleDateChange}
          InputLabelProps={{ shrink: true }}
          sx={{ bgcolor: 'white', borderRadius: 1 }}
        />
        <TextField
          label="Date To"
          type="date"
          name="to"
          value={dateTo}
          onChange={handleDateChange}
          InputLabelProps={{ shrink: true }}
          sx={{ bgcolor: 'white', borderRadius: 1 }}
        />
        <Button 
          variant="contained" 
          color="primary" 
          onClick={handleLoadData}
          sx={{ height: '56px' }}
        >
          Load Data
        </Button>
      </Box>

      {/* Enhanced Table Section with Thinner Rows */}
      <Box 
        sx={{
          position: 'relative',
          borderRadius: '8px',
          overflow: 'hidden',
          boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
        }}
      >
        {/* Semi-transparent white background */}
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            bgcolor: 'rgba(255, 255, 255, 0.9)',
            borderRadius: '8px',
          }}
        />
        
        <TableContainer
          sx={{
            position: 'relative',
            borderRadius: '8px',
            '& .MuiTableCell-root': {
              borderColor: 'rgba(224, 224, 224, 0.8)',
              // Reduced padding for more compact rows
              padding: '8px 16px',
              // Reduced line height for more compact text
              lineHeight: 1.2,
              fontSize: '0.875rem',
            },
            // Remove bottom border from the last row
            '& .MuiTableBody-root .MuiTableRow-root:last-child .MuiTableCell-root': {
              borderBottom: 'none',
            },
          }}
        >
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell 
                  sx={{ 
                    bgcolor: '#1976d2',
                    color: 'white',
                    width: '48px',
                    padding: '8px 16px',
                  }}
                >
                  <Checkbox
                    checked={selectedRows.length === data.length}
                    onChange={handleSelectAllChange}
                    sx={{
                      color: 'white',
                      '&.Mui-checked': {
                        color: 'white',
                      },
                      padding: 0,
                    }}
                  />
                </TableCell>
                <TableCell 
                  sx={{ 
                    bgcolor: '#1976d2',
                    color: 'white',
                    fontWeight: 'bold',
                    padding: '8px 16px',
                  }}
                >
                  Operator
                </TableCell>
                <TableCell 
                  sx={{ 
                    bgcolor: '#1976d2',
                    color: 'white',
                    fontWeight: 'bold',
                    padding: '8px 16px',
                  }}
                >
                  # Passes
                </TableCell>
                <TableCell 
                  sx={{ 
                    bgcolor: '#1976d2',
                    color: 'white',
                    fontWeight: 'bold',
                    padding: '8px 16px',
                  }}
                >
                  Cost
                </TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {data.map((row) => (
                <TableRow 
                  key={row.id}
                  sx={{
                    '&:hover': {
                      bgcolor: 'rgba(25, 118, 210, 0.04)',
                    },
                    // Reduced height for table rows
                    height: '40px',
                  }}
                >
                  <TableCell>
                    <Checkbox
                      checked={selectedRows.includes(row.id)}
                      onChange={(e) => handleCheckboxChange(e, row.id)}
                      sx={{ padding: 0 }}
                    />
                  </TableCell>
                  <TableCell sx={{ fontWeight: 500 }}>{row.operator}</TableCell>
                  <TableCell>{row.passes}</TableCell>
                  <TableCell>€{row.cost.toFixed(2)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Box>

      {/* Total Selected Section */}
      <Box 
        display="flex" 
        justifyContent="space-between" 
        alignItems="center"
        mt={3} 
        p={2}
        sx={{ 
          bgcolor: 'rgba(255, 255, 255, 0.9)',
          borderRadius: '8px',
          boxShadow: '0 2px 4px rgba(0, 0, 0, 0.05)',
        }}
      >
        <Typography 
          sx={{ 
            color: '#333',
            fontWeight: 500,
          }}
        >
          Total Selected: €{totalAmount.toFixed(2)}
        </Typography>
        <Button 
          variant="contained" 
          color="secondary" 
          onClick={handleSettleDebts}
          sx={{
            textTransform: 'none',
            fontWeight: 500,
          }}
        >
          Settle Selected Debts
        </Button>
      </Box>

      {/* Confirmation Dialog */}
      <Dialog 
        open={confirmOpen} 
        onClose={handleCloseDialog}
        PaperProps={{
          sx: {
            borderRadius: '8px',
            p: 2,
          },
        }}
      >
        <Box p={2}>
          <Typography 
            variant="h6" 
            sx={{ 
              mb: 2,
              color: '#333',
              fontWeight: 'bold',
            }}
          >
            Confirm Payment
          </Typography>
          <Typography sx={{ color: '#666' }}>
            Paying {selectedRows.length} debts totaling €{totalAmount.toFixed(2)}?
          </Typography>
          <Box 
            mt={3}
            display="flex"
            gap={1}
            justifyContent="flex-end"
          >
            <Button 
              onClick={handleCloseDialog}
              sx={{ textTransform: 'none' }}
            >
              Cancel
            </Button>
            <Button 
              onClick={handleConfirmSettlement} 
              variant="contained"
              color="primary"
              sx={{ textTransform: 'none' }}
            >
              Confirm
            </Button>
          </Box>
        </Box>
      </Dialog>
    </Container>
  );
};

export default DebtsPage;