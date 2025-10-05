import { useStore } from '../store/useStore';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export default function GraphPanel() {
  const chartData = useStore((state) => state.chartData);
  
  if (!chartData || chartData.length === 0) {
    return (
      <div className="flex items-center justify-center h-full text-terminal-dim font-mono text-sm">
        <div className="text-center">
          <div className="text-terminal-accent2 mb-2">[NO DATA]</div>
          <div>Execute a query with aggregations to view charts</div>
        </div>
      </div>
    );
  }
  
  return (
    <div className="p-4 space-y-6 overflow-y-auto">
      {chartData.map((chart, idx) => (
        <ChartRenderer key={idx} chart={chart} />
      ))}
    </div>
  );
}

function ChartRenderer({ chart }) {
  const COLORS = ['#dc2626', '#f97316', '#facc15', '#22c55e', '#3b82f6'];
  
  if (chart.type === 'metric') {
    return (
      <div className="border border-terminal-dim p-6 bg-black">
        <div className="text-terminal-dim text-xs font-mono mb-2">[{chart.title}]</div>
        <div className="text-terminal-accent2 text-4xl font-mono font-bold">
          {typeof chart.value === 'number' ? chart.value.toLocaleString() : chart.value}
        </div>
      </div>
    );
  }
  
  if (chart.type === 'line') {
    return (
      <div className="border border-terminal-dim p-4 bg-black">
        <div className="text-terminal-accent2 text-sm font-mono mb-4">[{chart.title}]</div>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={chart.data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
            <XAxis 
              dataKey="x" 
              stroke="#fff" 
              style={{ fontSize: '12px', fontFamily: 'monospace' }}
              angle={-45}
              textAnchor="end"
              height={80}
            />
            <YAxis 
              stroke="#fff" 
              style={{ fontSize: '12px', fontFamily: 'monospace' }}
            />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#000', 
                border: '1px solid #666',
                fontFamily: 'monospace',
                fontSize: '12px'
              }}
              labelStyle={{ color: '#f97316' }}
            />
            <Line 
              type="monotone" 
              dataKey="y" 
              stroke="#dc2626" 
              strokeWidth={2}
              dot={{ fill: '#dc2626', r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    );
  }
  
  if (chart.type === 'bar') {
    return (
      <div className="border border-terminal-dim p-4 bg-black">
        <div className="text-terminal-accent2 text-sm font-mono mb-4">[{chart.title}]</div>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chart.data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
            <XAxis 
              dataKey="x" 
              stroke="#fff" 
              style={{ fontSize: '12px', fontFamily: 'monospace' }}
              angle={-45}
              textAnchor="end"
              height={80}
            />
            <YAxis 
              stroke="#fff" 
              style={{ fontSize: '12px', fontFamily: 'monospace' }}
            />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#000', 
                border: '1px solid #666',
                fontFamily: 'monospace',
                fontSize: '12px'
              }}
              labelStyle={{ color: '#f97316' }}
            />
            <Bar dataKey="y" fill="#f97316">
              {chart.data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    );
  }
  
  if (chart.type === 'pie') {
    return (
      <div className="border border-terminal-dim p-4 bg-black">
        <div className="text-terminal-accent2 text-sm font-mono mb-4">[{chart.title}]</div>
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={chart.data}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={(entry) => `${entry.x}: ${entry.y}`}
              outerRadius={80}
              fill="#8884d8"
              dataKey="y"
            >
              {chart.data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#000', 
                border: '1px solid #666',
                fontFamily: 'monospace',
                fontSize: '12px'
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    );
  }
  
  return null;
}