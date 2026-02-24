import { useState, useMemo } from 'react';
import { cn } from '@utils/cn';
import { Button } from '@components/common/Button';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Area,
  AreaChart,
} from 'recharts';
import {
  TrendingUp,
  TrendingDown,
  Download,
  BarChart3,
  LineChart as LineChartIcon,
  PieChart,
  ChevronDown,
  IndianRupee,
  ShoppingBag,
  Package,
  Star,
} from 'lucide-react';

type ChartType = 'line' | 'bar' | 'area';
type DateRange = '7d' | '30d' | '90d' | '1y' | 'custom';
type MetricType = 'revenue' | 'orders' | 'both';

interface SalesData {
  date: string;
  revenue: number;
  orders: number;
  customers: number;
}

interface TopProduct {
  id: string;
  name: string;
  image_url?: string;
  total_sold: number;
  revenue: number;
}

interface SalesChartProps {
  data: SalesData[];
  topProducts: TopProduct[];
  isLoading?: boolean;
}

const dateRangeOptions: { id: DateRange; label: string }[] = [
  { id: '7d', label: 'Last 7 Days' },
  { id: '30d', label: 'Last 30 Days' },
  { id: '90d', label: 'Last 3 Months' },
  { id: '1y', label: 'Last Year' },
  { id: 'custom', label: 'Custom Range' },
];

function CustomTooltip({
  active,
  payload,
  label,
  metricType,
}: {
  active?: boolean;
  payload?: Array<{ color: string; name: string; value: number }>;
  label?: string;
  metricType: MetricType;
}) {
  if (active && payload && payload.length) {
    return (
      <div className="rounded-lg border border-gray-200 bg-white p-3 shadow-lg">
        <p className="mb-2 text-sm font-medium text-gray-900">
          {new Date(label || '').toLocaleDateString('en-IN', {
            weekday: 'short',
            day: 'numeric',
            month: 'short',
          })}
        </p>
        {payload.map((entry, index) => (
          <div key={index} className="flex items-center gap-2 text-sm">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: entry.color }}
            />
            <span className="text-gray-600">{entry.name}:</span>
            <span className="font-medium text-gray-900">
              {entry.name === 'Revenue'
                ? new Intl.NumberFormat('en-IN', {
                    style: 'currency',
                    currency: 'INR',
                    maximumFractionDigits: 0,
                  }).format(entry.value)
                : entry.value.toLocaleString()}
            </span>
          </div>
        ))}
      </div>
    );
  }
  return null;
}

function MetricCard({
  title,
  value,
  change,
  icon: Icon,
  trend,
}: {
  title: string;
  value: string;
  change?: number;
  icon: React.ElementType;
  trend?: 'up' | 'down';
}) {
  return (
    <div className="rounded-xl bg-white p-5 shadow-sm ring-1 ring-gray-100">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="mt-2 text-2xl font-bold text-gray-900">{value}</p>
        </div>
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary-100">
          <Icon className="h-5 w-5 text-primary-600" />
        </div>
      </div>
      {change !== undefined && (
        <div className="mt-3 flex items-center gap-2">
          <span
            className={cn(
              'flex items-center gap-1 text-sm font-medium',
              change >= 0 ? 'text-green-600' : 'text-red-600'
            )}
          >
            {change >= 0 ? (
              <TrendingUp className="h-4 w-4" />
            ) : (
              <TrendingDown className="h-4 w-4" />
            )}
            {Math.abs(change)}%
          </span>
          <span className="text-sm text-gray-500">vs previous period</span>
        </div>
      )}
    </div>
  );
}

function TopProductsTable({ products }: { products: TopProduct[] }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white">
      <div className="border-b border-gray-100 p-4">
        <h3 className="font-semibold text-gray-900">Top Products</h3>
      </div>
      <div className="divide-y divide-gray-100">
        {products.slice(0, 5).map((product, index) => (
          <div key={product.id} className="flex items-center gap-4 p-4">
            <span
              className={cn(
                'flex h-8 w-8 items-center justify-center rounded-full text-sm font-bold',
                index === 0 && 'bg-yellow-100 text-yellow-700',
                index === 1 && 'bg-gray-100 text-gray-700',
                index === 2 && 'bg-orange-100 text-orange-700',
                index > 2 && 'bg-gray-50 text-gray-500'
              )}
            >
              {index + 1}
            </span>
            {product.image_url ? (
              <img
                src={product.image_url}
                alt={product.name}
                className="h-12 w-12 rounded-lg object-cover"
              />
            ) : (
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-gray-100">
                <Package className="h-5 w-5 text-gray-400" />
              </div>
            )}
            <div className="flex-1 min-w-0">
              <p className="truncate font-medium text-gray-900">{product.name}</p>
              <p className="text-sm text-gray-500">{product.total_sold} sold</p>
            </div>
            <div className="text-right">
              <p className="font-medium text-gray-900">
                {new Intl.NumberFormat('en-IN', {
                  style: 'currency',
                  currency: 'INR',
                  maximumFractionDigits: 0,
                }).format(product.revenue)}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function SalesChart({ data, topProducts, isLoading }: SalesChartProps) {
  const [chartType, setChartType] = useState<ChartType>('line');
  const [dateRange, setDateRange] = useState<DateRange>('30d');
  const [metricType, setMetricType] = useState<MetricType>('both');
  

  // Calculate summary metrics
  const metrics = useMemo(() => {
    const totalRevenue = data.reduce((sum, d) => sum + d.revenue, 0);
    const totalOrders = data.reduce((sum, d) => sum + d.orders, 0);
    const totalCustomers = data.reduce((sum, d) => sum + d.customers, 0);
    const avgOrderValue = totalOrders > 0 ? totalRevenue / totalOrders : 0;

    return {
      totalRevenue,
      totalOrders,
      totalCustomers,
      avgOrderValue,
    };
  }, [data]);

  // Format data for chart
  const chartData = useMemo(() => {
    return data.map((d) => ({
      ...d,
      date: new Date(d.date).toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'short',
      }),
    }));
  }, [data]);

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(value);
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 animate-pulse rounded-xl bg-gray-100" />
          ))}
        </div>
        <div className="h-96 animate-pulse rounded-xl bg-gray-100" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Metrics Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          title="Total Revenue"
          value={formatCurrency(metrics.totalRevenue)}
          change={12.5}
          icon={IndianRupee}
          trend="up"
        />
        <MetricCard
          title="Total Orders"
          value={metrics.totalOrders.toLocaleString()}
          change={8.2}
          icon={ShoppingBag}
          trend="up"
        />
        <MetricCard
          title="Average Order Value"
          value={formatCurrency(metrics.avgOrderValue)}
          change={-2.1}
          icon={TrendingUp}
          trend="down"
        />
        <MetricCard
          title="Unique Customers"
          value={metrics.totalCustomers.toLocaleString()}
          change={15.3}
          icon={Star}
          trend="up"
        />
      </div>

      {/* Chart Section */}
      <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        {/* Chart Header */}
        <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Sales Analytics</h2>
            <p className="text-sm text-gray-500">
              Track your revenue and order trends over time
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Date Range Selector */}
            <div className="relative">
              <select
                value={dateRange}
                onChange={(e) => setDateRange(e.target.value as DateRange)}
                className="h-9 appearance-none rounded-lg border border-gray-300 bg-white pl-3 pr-8 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
              >
                {dateRangeOptions.map((option) => (
                  <option key={option.id} value={option.id}>
                    {option.label}
                  </option>
                ))}
              </select>
              <ChevronDown className="pointer-events-none absolute right-2 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
            </div>

            {/* Metric Type Toggle */}
            <div className="flex rounded-lg border border-gray-300 p-1">
              {(['revenue', 'orders', 'both'] as MetricType[]).map((metric) => (
                <button
                  key={metric}
                  onClick={() => setMetricType(metric)}
                  className={cn(
                    'rounded-md px-3 py-1 text-xs font-medium capitalize transition-colors',
                    metricType === metric
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-50'
                  )}
                >
                  {metric}
                </button>
              ))}
            </div>

            {/* Chart Type Toggle */}
            <div className="flex rounded-lg border border-gray-300 p-1">
              <button
                onClick={() => setChartType('line')}
                className={cn(
                  'rounded-md p-1.5 transition-colors',
                  chartType === 'line'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-600 hover:bg-gray-50'
                )}
                title="Line Chart"
              >
                <LineChartIcon className="h-4 w-4" />
              </button>
              <button
                onClick={() => setChartType('bar')}
                className={cn(
                  'rounded-md p-1.5 transition-colors',
                  chartType === 'bar'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-600 hover:bg-gray-50'
                )}
                title="Bar Chart"
              >
                <BarChart3 className="h-4 w-4" />
              </button>
              <button
                onClick={() => setChartType('area')}
                className={cn(
                  'rounded-md p-1.5 transition-colors',
                  chartType === 'area'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-600 hover:bg-gray-50'
                )}
                title="Area Chart"
              >
                <PieChart className="h-4 w-4" />
              </button>
            </div>

            <Button variant="outline" size="sm">
              <Download className="mr-2 h-4 w-4" />
              Export
            </Button>
          </div>
        </div>

        {/* Chart */}
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            {chartType === 'line' && (
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis
                  dataKey="date"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis
                  yAxisId="left"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => `₹${value / 1000}k`}
                  hide={metricType === 'orders'}
                />
                <YAxis
                  yAxisId="right"
                  orientation="right"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                  hide={metricType === 'revenue'}
                />
                <Tooltip content={<CustomTooltip metricType={metricType} />} />
                <Legend />
                {(metricType === 'revenue' || metricType === 'both') && (
                  <Line
                    yAxisId="left"
                    type="monotone"
                    dataKey="revenue"
                    name="Revenue"
                    stroke="#2563eb"
                    strokeWidth={2}
                    dot={{ fill: '#2563eb', strokeWidth: 2 }}
                    activeDot={{ r: 6 }}
                  />
                )}
                {(metricType === 'orders' || metricType === 'both') && (
                  <Line
                    yAxisId={metricType === 'both' ? 'right' : 'left'}
                    type="monotone"
                    dataKey="orders"
                    name="Orders"
                    stroke="#16a34a"
                    strokeWidth={2}
                    dot={{ fill: '#16a34a', strokeWidth: 2 }}
                    activeDot={{ r: 6 }}
                  />
                )}
              </LineChart>
            )}

            {chartType === 'bar' && (
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis
                  dataKey="date"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis
                  yAxisId="left"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => `₹${value / 1000}k`}
                  hide={metricType === 'orders'}
                />
                <YAxis
                  yAxisId="right"
                  orientation="right"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                  hide={metricType === 'revenue'}
                />
                <Tooltip content={<CustomTooltip metricType={metricType} />} />
                <Legend />
                {(metricType === 'revenue' || metricType === 'both') && (
                  <Bar
                    yAxisId="left"
                    dataKey="revenue"
                    name="Revenue"
                    fill="#2563eb"
                    radius={[4, 4, 0, 0]}
                  />
                )}
                {(metricType === 'orders' || metricType === 'both') && (
                  <Bar
                    yAxisId={metricType === 'both' ? 'right' : 'left'}
                    dataKey="orders"
                    name="Orders"
                    fill="#16a34a"
                    radius={[4, 4, 0, 0]}
                  />
                )}
              </BarChart>
            )}

            {chartType === 'area' && (
              <AreaChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis
                  dataKey="date"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis
                  yAxisId="left"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => `₹${value / 1000}k`}
                  hide={metricType === 'orders'}
                />
                <YAxis
                  yAxisId="right"
                  orientation="right"
                  stroke="#6b7280"
                  fontSize={12}
                  tickLine={false}
                  hide={metricType === 'revenue'}
                />
                <Tooltip content={<CustomTooltip metricType={metricType} />} />
                <Legend />
                {(metricType === 'revenue' || metricType === 'both') && (
                  <Area
                    yAxisId="left"
                    type="monotone"
                    dataKey="revenue"
                    name="Revenue"
                    stroke="#2563eb"
                    fill="#2563eb"
                    fillOpacity={0.2}
                    strokeWidth={2}
                  />
                )}
                {(metricType === 'orders' || metricType === 'both') && (
                  <Area
                    yAxisId={metricType === 'both' ? 'right' : 'left'}
                    type="monotone"
                    dataKey="orders"
                    name="Orders"
                    stroke="#16a34a"
                    fill="#16a34a"
                    fillOpacity={0.2}
                    strokeWidth={2}
                  />
                )}
              </AreaChart>
            )}
          </ResponsiveContainer>
        </div>
      </div>

      {/* Top Products */}
      <TopProductsTable products={topProducts} />
    </div>
  );
}

export default SalesChart;
