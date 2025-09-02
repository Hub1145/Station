// Charts-specific JavaScript functionality

class TradingChart {
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.chart = null;
        this.candlestickSeries = null;
        this.indicators = {};
        this.options = {
            width: 800,
            height: 400,
            ...options
        };
        
        this.init();
    }
    
    init() {
        const container = document.getElementById(this.containerId);
        if (!container) {
            console.error('Chart container not found:', this.containerId);
            return;
        }
        
        this.chart = LightweightCharts.createChart(container, {
            width: this.options.width,
            height: this.options.height,
            rightPriceScale: {
                scaleMargins: {
                    top: 0.1,
                    bottom: 0.1,
                },
            },
            timeScale: {
                timeVisible: true,
                secondsVisible: false,
            },
            grid: {
                horzLines: {
                    color: 'rgba(42, 46, 57, 0.5)',
                },
                vertLines: {
                    color: 'rgba(42, 46, 57, 0.5)',
                },
            },
            layout: {
                backgroundColor: 'transparent',
                textColor: 'rgba(255, 255, 255, 0.9)',
            },
        });
        
        this.candlestickSeries = this.chart.addCandlestickSeries({
            upColor: '#26a69a',
            downColor: '#ef5350',
            borderVisible: false,
            wickUpColor: '#26a69a',
            wickDownColor: '#ef5350',
        });
    }
    
    setData(data) {
        if (!this.candlestickSeries || !data) return;
        
        const formattedData = data.map(bar => ({
            time: bar.time,
            open: bar.open,
            high: bar.high,
            low: bar.low,
            close: bar.close
        }));
        
        this.candlestickSeries.setData(formattedData);
        return formattedData;
    }
    
    addSMA(data, period = 20, color = '#2196F3') {
        const smaData = this.calculateSMA(data, period);
        const smaSeries = this.chart.addLineSeries({
            color: color,
            lineWidth: 2,
        });
        smaSeries.setData(smaData);
        this.indicators[`sma_${period}`] = smaSeries;
        return smaSeries;
    }
    
    addEMA(data, period = 20, color = '#FF9800') {
        const emaData = this.calculateEMA(data, period);
        const emaSeries = this.chart.addLineSeries({
            color: color,
            lineWidth: 2,
        });
        emaSeries.setData(emaData);
        this.indicators[`ema_${period}`] = emaSeries;
        return emaSeries;
    }
    
    addVolumeSeries(data) {
        const volumeSeries = this.chart.addHistogramSeries({
            color: '#26a69a',
            priceFormat: {
                type: 'volume',
            },
            priceScaleId: '',
        });
        
        const volumeData = data.map(bar => ({
            time: bar.time,
            value: bar.volume,
            color: bar.close >= bar.open ? '#26a69a' : '#ef5350'
        }));
        
        volumeSeries.setData(volumeData);
        this.chart.priceScale('').applyOptions({
            scaleMargins: {
                top: 0.8,
                bottom: 0,
            },
        });
        
        this.indicators.volume = volumeSeries;
        return volumeSeries;
    }
    
    calculateSMA(data, period) {
        const smaData = [];
        for (let i = period - 1; i < data.length; i++) {
            let sum = 0;
            for (let j = i - period + 1; j <= i; j++) {
                sum += data[j].close;
            }
            smaData.push({
                time: data[i].time,
                value: sum / period
            });
        }
        return smaData;
    }
    
    calculateEMA(data, period) {
        const emaData = [];
        const multiplier = 2 / (period + 1);
        let ema = data[0].close;
        
        emaData.push({
            time: data[0].time,
            value: ema
        });
        
        for (let i = 1; i < data.length; i++) {
            ema = (data[i].close * multiplier) + (ema * (1 - multiplier));
            emaData.push({
                time: data[i].time,
                value: ema
            });
        }
        
        return emaData;
    }
    
    calculateRSI(data, period = 14) {
        const rsiData = [];
        const prices = data.map(bar => bar.close);
        
        for (let i = period; i < prices.length; i++) {
            const gains = [];
            const losses = [];
            
            for (let j = i - period + 1; j <= i; j++) {
                const change = prices[j] - prices[j - 1];
                if (change > 0) {
                    gains.push(change);
                    losses.push(0);
                } else {
                    gains.push(0);
                    losses.push(Math.abs(change));
                }
            }
            
            const avgGain = gains.reduce((a, b) => a + b, 0) / period;
            const avgLoss = losses.reduce((a, b) => a + b, 0) / period;
            
            if (avgLoss === 0) {
                rsiData.push({
                    time: data[i].time,
                    value: 100
                });
                continue;
            }
            
            const rs = avgGain / avgLoss;
            const rsi = 100 - (100 / (1 + rs));
            
            rsiData.push({
                time: data[i].time,
                value: rsi
            });
        }
        
        return rsiData;
    }
    
    addPriceLine(price, options = {}) {
        const defaultOptions = {
            price: price,
            color: '#be1238',
            lineWidth: 2,
            lineStyle: 2,
            axisLabelVisible: true,
            title: `Price: ${price}`,
        };
        
        return this.chart.addPriceLine({
            ...defaultOptions,
            ...options
        });
    }
    
    removeIndicator(name) {
        if (this.indicators[name]) {
            this.chart.removeSeries(this.indicators[name]);
            delete this.indicators[name];
        }
    }
    
    resize(width, height) {
        if (this.chart) {
            this.chart.applyOptions({
                width: width || this.options.width,
                height: height || this.options.height
            });
        }
    }
    
    destroy() {
        if (this.chart) {
            this.chart.remove();
            this.chart = null;
            this.candlestickSeries = null;
            this.indicators = {};
        }
    }
}

class RSIChart {
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.chart = null;
        this.rsiSeries = null;
        this.options = {
            width: 800,
            height: 150,
            ...options
        };
        
        this.init();
    }
    
    init() {
        const container = document.getElementById(this.containerId);
        if (!container) {
            console.error('RSI chart container not found:', this.containerId);
            return;
        }
        
        this.chart = LightweightCharts.createChart(container, {
            width: this.options.width,
            height: this.options.height,
            rightPriceScale: {
                scaleMargins: {
                    top: 0.1,
                    bottom: 0.1,
                },
                mode: 0,
            },
            timeScale: {
                visible: false,
            },
            grid: {
                horzLines: {
                    color: 'rgba(42, 46, 57, 0.5)',
                },
                vertLines: {
                    color: 'rgba(42, 46, 57, 0.5)',
                },
            },
            layout: {
                backgroundColor: 'transparent',
                textColor: 'rgba(255, 255, 255, 0.9)',
            },
        });
        
        this.rsiSeries = this.chart.addLineSeries({
            color: '#9C27B0',
            lineWidth: 2,
        });
        
        // Add horizontal lines at 30 and 70
        this.chart.addPriceLine({
            price: 30,
            color: '#ef5350',
            lineWidth: 1,
            lineStyle: 1,
            axisLabelVisible: true,
            title: 'Oversold (30)',
        });
        
        this.chart.addPriceLine({
            price: 70,
            color: '#ef5350',
            lineWidth: 1,
            lineStyle: 1,
            axisLabelVisible: true,
            title: 'Overbought (70)',
        });
    }
    
    setData(rsiData) {
        if (this.rsiSeries) {
            this.rsiSeries.setData(rsiData);
        }
    }
    
    resize(width, height) {
        if (this.chart) {
            this.chart.applyOptions({
                width: width || this.options.width,
                height: height || this.options.height
            });
        }
    }
    
    destroy() {
        if (this.chart) {
            this.chart.remove();
            this.chart = null;
            this.rsiSeries = null;
        }
    }
}

// Chart utilities
class ChartUtils {
    static formatTimeForChart(timestamp) {
        if (timestamp instanceof Date) {
            return timestamp.getTime() / 1000;
        }
        return new Date(timestamp).getTime() / 1000;
    }
    
    static calculateBollingerBands(data, period = 20, stdDev = 2) {
        const smaData = [];
        const upperBand = [];
        const lowerBand = [];
        
        for (let i = period - 1; i < data.length; i++) {
            // Calculate SMA
            let sum = 0;
            for (let j = i - period + 1; j <= i; j++) {
                sum += data[j].close;
            }
            const sma = sum / period;
            
            // Calculate standard deviation
            let variance = 0;
            for (let j = i - period + 1; j <= i; j++) {
                variance += Math.pow(data[j].close - sma, 2);
            }
            const standardDeviation = Math.sqrt(variance / period);
            
            smaData.push({
                time: data[i].time,
                value: sma
            });
            
            upperBand.push({
                time: data[i].time,
                value: sma + (standardDeviation * stdDev)
            });
            
            lowerBand.push({
                time: data[i].time,
                value: sma - (standardDeviation * stdDev)
            });
        }
        
        return {
            sma: smaData,
            upperBand: upperBand,
            lowerBand: lowerBand
        };
    }
    
    static calculateMACD(data, fastPeriod = 12, slowPeriod = 26, signalPeriod = 9) {
        // This is a simplified MACD calculation
        const fastEMA = this.calculateEMA(data, fastPeriod);
        const slowEMA = this.calculateEMA(data, slowPeriod);
        
        const macdLine = [];
        for (let i = 0; i < Math.min(fastEMA.length, slowEMA.length); i++) {
            macdLine.push({
                time: fastEMA[i].time,
                value: fastEMA[i].value - slowEMA[i].value
            });
        }
        
        const signalLine = this.calculateEMA(macdLine, signalPeriod);
        
        const histogram = [];
        for (let i = 0; i < Math.min(macdLine.length, signalLine.length); i++) {
            histogram.push({
                time: macdLine[i].time,
                value: macdLine[i].value - signalLine[i].value
            });
        }
        
        return {
            macdLine: macdLine,
            signalLine: signalLine,
            histogram: histogram
        };
    }
    
    static calculateEMA(data, period) {
        const emaData = [];
        const multiplier = 2 / (period + 1);
        let ema = data[0].close || data[0].value;
        
        emaData.push({
            time: data[0].time,
            value: ema
        });
        
        for (let i = 1; i < data.length; i++) {
            const price = data[i].close || data[i].value;
            ema = (price * multiplier) + (ema * (1 - multiplier));
            emaData.push({
                time: data[i].time,
                value: ema
            });
        }
        
        return emaData;
    }
}

// Export classes for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        TradingChart,
        RSIChart,
        ChartUtils
    };
}
