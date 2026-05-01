//+------------------------------------------------------------------+
//|                                    SYSTEM_AI_ULTIMATE_V4.mq5     |
//|                        Pablo Ez. Moscardo - Punto & Coma trading |
//|           Sistema de IA con Deep Learning y Reconocimiento Total |
//+------------------------------------------------------------------+
#property copyright "Pablo Ez. Moscardo - Punto & Coma trading"
#property link      "https://www.puntoicoma.systes.net"
#property version   "4.00"
#property strict

#include <Trade\Trade.mqh>

//--- Input Parameters
input group "=== CONFIGURACIÓN BÁSICA ==="
input double RiskPercentage = 1.0;           // Riesgo por operación (%)
input double MaxDailyLoss = 3.0;             // Pérdida máxima diaria (%)
input int    MagicNumber = 400001;           // Magic Number

input group "=== MACHINE LEARNING ==="
input bool   EnableLearning = true;          // Activar Aprendizaje
input int    LearningMemory = 150;           // Memoria de operaciones
input double MutationRate = 0.15;            // Tasa de mutación
input int    GenerationSize = 25;            // Tamaño de población
input double ElitismRate = 0.2;              // % Elite a conservar

input group "=== NEURAL NETWORK ==="
input int    InputNeurons = 25;              // Neuronas entrada (ampliado)
input int    HiddenLayer1 = 40;              // Capa oculta 1
input int    HiddenLayer2 = 30;              // Capa oculta 2
input int    HiddenLayer3 = 20;              // Capa oculta 3 (nueva)
input int    OutputNeurons = 3;              // Salida (Buy/Sell/Hold)
input double LearningRateNN = 0.01;          // Learning rate

input group "=== PATTERN RECOGNITION ==="
input bool   UseCandlePatterns = true;       // Patrones de velas
input bool   UseVolumeProfile = true;        // Perfil de volumen
input bool   UseMarketStructure = true;      // Estructura de mercado
input bool   UseSeasonality = true;          // Estacionalidad
input bool   UseCorrelation = true;          // Correlación con otros mercados

input group "=== DYNAMIC STOP LOSS ==="
input bool   UseDynamicStop = true;          // Stop dinámico
input double VolatilityMultiplier = 1.5;     // Multiplicador ATR para stop
input bool   UseStructureStop = true;        // Stop en estructura
input bool   UseTimeBasedStop = true;        // Stop por tiempo

input group "=== ALERTAS Y NOTIFICACIONES ==="
input bool   EnableAlerts = true;            // Activar alertas
input double HighProbabilityThreshold = 0.80;// Umbral alta probabilidad
input bool   SendEmailAlerts = false;        // Enviar emails
input bool   SendPushAlerts = true;          // Notificaciones push

input group "=== FILTROS DE ENTRADA ==="
input bool   UseATRFilter = true;            // Usar filtro de ATR
input bool   UseTradesPerDayLimit = true;    // Limitar trades por día

input group "=== CORRELACIÓN CON OTROS MERCADOS ==="
input string SPXSymbol = "US500";            // Símbolo S&P500
input string VIXSymbol = "VIX";              // Símbolo VIX
input string GoldSymbol = "XAUUSD";          // Símbolo Oro
input bool   UseMultiMarketAnalysis = true;  // Análisis multi-mercado

//+------------------------------------------------------------------+
//| Estructuras Mejoradas                                             |
//+------------------------------------------------------------------+
struct Gene
{
   int      lookbackPeriod;
   double   minRange;
   double   stopLossMultiplier;
   double   takeProfitMultiplier1;
   double   takeProfitMultiplier2;
   double   partialClosePercent;
   int      atrPeriod;
   double   atrMultiplier;
   int      maPeriod;
   double   volumeMultiplier;
   double   aggressiveness;
   int      maxTradesPerDay;
   double   dynamicStopMultiplier;
   int      timeBasedStopMinutes;
   
   double   fitness;
   int      tradesCount;
   double   winRate;
   double   profitFactor;
   double   sharpeRatio;
   double   maxDrawdown;
   double   recoveryFactor;
};

struct NeuralNetwork
{
   double   weightsInput[][40];
   double   weightsHidden1[][30];
   double   weightsHidden2[][20];
   double   weightsHidden3[][3];
   
   double   biasHidden1[40];
   double   biasHidden2[30];
   double   biasHidden3[20];
   double   biasOutput[3];
   
   double   activationInput[25];
   double   activationHidden1[40];
   double   activationHidden2[30];
   double   activationHidden3[20];
   double   activationOutput[3];
   
   double   dropout1[40];
   double   dropout2[30];
   double   dropout3[20];
};

struct TradeMemory
{
   datetime timestamp;
   double   entryPrice;
   double   exitPrice;
   double   profit;
   int      direction;
   double   marketFeatures[25];
   bool     wasWinner;
   double   holdingTime;
   string   exitReason;
   double   atrAtEntry;
   double   volatilityAtEntry;
   int      hourOfDay;
   int      dayOfWeek;
   double   trendStrength;
   string   candlePattern;
   double   correlationSPX;
   double   correlationVIX;
   double   volumeProfile;
   double   marketStructure;
};

struct CandlePattern
{
   string   name;
   bool     isBullish;
   double   reliability;
   datetime detectedAt;
};

struct MarketCorrelation
{
   double   spxCorrelation;
   double   vixCorrelation;
   double   goldCorrelation;
   double   dollarCorrelation;
   datetime lastUpdate;
};

//+------------------------------------------------------------------+
//| Variables Globales                                               |
//+------------------------------------------------------------------+
Gene              currentGene;
Gene              genePopulation[];
NeuralNetwork     neuralNet;
TradeMemory       tradeHistory[];
CandlePattern     detectedPatterns[];
MarketCorrelation marketCorr;
CTrade            trade;

ulong        positionTicket = 0;
double       entryPrice = 0;
double       stopPrice = 0;
double       tp1Price = 0;
double       tp2Price = 0;
bool         tp1Hit = false;
datetime     lastDay = 0;
datetime     lastLearningUpdate = 0;
datetime     lastCorrelationUpdate = 0;
datetime     tradeEntryTime = 0;
double       startDayBalance = 0;
double       dailyPnL = 0;
int          currentGeneration = 0;

// Handles de indicadores
int    atrHandle = 0;
int    maHandle = 0;
int    rsiHandle = 0;
int    macdHandle = 0;
int    bbHandle = 0;
int    adxHandle = 0;
int    stochHandle = 0;
int    cciHandle = 0;

// Performance tracking
double totalProfit = 0;
double totalLoss = 0;
int    totalWins = 0;
int    totalLosses = 0;
double peakBalance = 0;
double maxDrawdown = 0;

//+------------------------------------------------------------------+
//| Inicialización                                                    |
//+------------------------------------------------------------------+
int OnInit()
{
   if(!SymbolSelect(Symbol(), true))
   {
      Print("❌ Error: Symbol not available!");
      return(INIT_FAILED);
   }
   
   Print("🚀 Iniciando Sistema Ultimate AI v4.0...");
   
   trade.SetExpertMagicNumber(MagicNumber);
   trade.SetDeviationInPoints(10);
   
   // Inicializar indicadores
   atrHandle = iATR(Symbol(), PERIOD_CURRENT, 14);
   maHandle = iMA(Symbol(), PERIOD_CURRENT, 50, 0, MODE_EMA, PRICE_CLOSE);
   rsiHandle = iRSI(Symbol(), PERIOD_CURRENT, 14, PRICE_CLOSE);

   macdHandle = iMACD(Symbol(), PERIOD_CURRENT, 12, 26, 9, PRICE_CLOSE);
   bbHandle = iBands(Symbol(), PERIOD_CURRENT, 20, 0, 2, PRICE_CLOSE);
   adxHandle = iADX(Symbol(), PERIOD_CURRENT, 14);
   stochHandle = iStochastic(Symbol(), PERIOD_CURRENT, 14, 3, 3, MODE_SMA, STO_LOWHIGH);
   cciHandle = iCCI(Symbol(), PERIOD_CURRENT, 14, PRICE_TYPICAL);
   
   InitializeNeuralNetwork();
   
   if(!LoadPopulation())
   {
      Print("📊 Creando población inicial...");
      InitializePopulation();
   }
   else
   {
      Print("✅ Población cargada");
   }
   
   currentGene = SelectBestGene();
   LoadTradeHistory();
   
   lastDay = TimeCurrent();
   startDayBalance = AccountInfoDouble(ACCOUNT_BALANCE);
   peakBalance = startDayBalance;
   
   Print("🎯 Sistema listo - Balance: $", startDayBalance);
   Print("🧬 Generación: ", currentGeneration, " - Fitness: ", DoubleToString(currentGene.fitness, 2));
   
   if(EnableAlerts)
      Print("🔔 Sistema de alertas activado");
   
   return(INIT_SUCCEEDED);
}

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   SavePopulation();
   SaveTradeHistory();
   SaveNeuralNetwork();
   
   if(atrHandle != 0) IndicatorRelease(atrHandle);
   if(maHandle != 0) IndicatorRelease(maHandle);
   if(rsiHandle != 0) IndicatorRelease(rsiHandle);
   if(macdHandle != 0) IndicatorRelease(macdHandle);
   if(bbHandle != 0) IndicatorRelease(bbHandle);
   if(adxHandle != 0) IndicatorRelease(adxHandle);
   if(stochHandle != 0) IndicatorRelease(stochHandle);
   if(cciHandle != 0) IndicatorRelease(cciHandle);
   
   Print("💾 Sistema detenido");
   PrintFinalStatistics();
}

//+------------------------------------------------------------------+
void OnTick()
{
   datetime currentDay = iTime(Symbol(), PERIOD_D1, 0);
   if(currentDay != lastDay)
   {
      OnNewDay();
      lastDay = currentDay;
   }
   
   // Control pérdida diaria
   dailyPnL = AccountInfoDouble(ACCOUNT_BALANCE) - startDayBalance;
   if((dailyPnL / startDayBalance * 100) <= -MaxDailyLoss)
   {
      if(PositionSelectByTicket(positionTicket))
         ClosePosition("Max daily loss");
      return;
   }
   
   // Actualizar correlaciones (cada 5 minutos)
   if(UseMultiMarketAnalysis && TimeCurrent() - lastCorrelationUpdate >= 300)
   {
      UpdateMarketCorrelations();
      lastCorrelationUpdate = TimeCurrent();
   }
   
   // Aprendizaje (cada hora)
   if(EnableLearning && TimeCurrent() - lastLearningUpdate >= 3600)
   {
      PerformLearning();
      lastLearningUpdate = TimeCurrent();
   }
   
   // Gestión de posición
   if(PositionSelectByTicket(positionTicket))
   {
      ManagePositionAdvanced();
      return;
   }
   
   // Detectar patrones de velas
   if(UseCandlePatterns)
      DetectCandlePatterns();
   
   // Evaluar entrada con IA
   EvaluateEntryAdvanced();
}

//+------------------------------------------------------------------+
//| Inicializar Red Neuronal (4 capas)                               |
//+------------------------------------------------------------------+
void InitializeNeuralNetwork()
{
   // Redimensionar solo la primera dimensión (la segunda ya está fija en la estructura)
   ArrayResize(neuralNet.weightsInput, InputNeurons);
   for(int i = 0; i < InputNeurons; i++)
      for(int j = 0; j < HiddenLayer1; j++)
         neuralNet.weightsInput[i][j] = (MathRand() / 32768.0 - 0.5) * 2.0 * MathSqrt(2.0 / InputNeurons);
   
   ArrayResize(neuralNet.weightsHidden1, HiddenLayer1);
   for(int i = 0; i < HiddenLayer1; i++)
      for(int j = 0; j < HiddenLayer2; j++)
         neuralNet.weightsHidden1[i][j] = (MathRand() / 32768.0 - 0.5) * 2.0 * MathSqrt(2.0 / HiddenLayer1);
   
   ArrayResize(neuralNet.weightsHidden2, HiddenLayer2);
   for(int i = 0; i < HiddenLayer2; i++)
      for(int j = 0; j < HiddenLayer3; j++)
         neuralNet.weightsHidden2[i][j] = (MathRand() / 32768.0 - 0.5) * 2.0 * MathSqrt(2.0 / HiddenLayer2);
   
   ArrayResize(neuralNet.weightsHidden3, HiddenLayer3);
   for(int i = 0; i < HiddenLayer3; i++)
      for(int j = 0; j < OutputNeurons; j++)
         neuralNet.weightsHidden3[i][j] = (MathRand() / 32768.0 - 0.5) * 2.0 * MathSqrt(2.0 / HiddenLayer3);
   
   ArrayInitialize(neuralNet.biasHidden1, 0);
   ArrayInitialize(neuralNet.biasHidden2, 0);
   ArrayInitialize(neuralNet.biasHidden3, 0);
   ArrayInitialize(neuralNet.biasOutput, 0);
}

//+------------------------------------------------------------------+
void InitializePopulation()
{
   ArrayResize(genePopulation, GenerationSize);
   
   for(int i = 0; i < GenerationSize; i++)
   {
      genePopulation[i].lookbackPeriod = 3 + MathRand() % 18;
      // REDUCIDO: minRange más bajo para permitir operar en mercados menos volátiles
      genePopulation[i].minRange = 0.0001 + (MathRand() / 32768.0) * 0.5;  // Mucho más permisivo
      genePopulation[i].stopLossMultiplier = 0.5 + (MathRand() / 32768.0) * 2.5;
      genePopulation[i].takeProfitMultiplier1 = 1.5 + (MathRand() / 32768.0) * 3.5;
      genePopulation[i].takeProfitMultiplier2 = 3.0 + (MathRand() / 32768.0) * 7.0;
      genePopulation[i].partialClosePercent = 25 + MathRand() % 51;
      genePopulation[i].atrPeriod = 7 + MathRand() % 24;
      // REDUCIDO: atrMultiplier más bajo para que el filtro ATR sea menos estricto
      genePopulation[i].atrMultiplier = 0.1 + (MathRand() / 32768.0) * 0.5;  // Mucho más permisivo
      genePopulation[i].maPeriod = 20 + MathRand() % 181;
      genePopulation[i].volumeMultiplier = 0.8 + (MathRand() / 32768.0) * 1.5;
      genePopulation[i].aggressiveness = 0.5 + (MathRand() / 32768.0) * 1.8;
      // AUMENTADO: permitir más trades por día
      genePopulation[i].maxTradesPerDay = 3 + MathRand() % 8;  // Entre 3 y 10 trades por día
      genePopulation[i].dynamicStopMultiplier = 1.0 + (MathRand() / 32768.0) * 2.0;
      genePopulation[i].timeBasedStopMinutes = 30 + MathRand() % 211;
      
      genePopulation[i].fitness = 0;
      genePopulation[i].tradesCount = 0;
      genePopulation[i].winRate = 0;
      genePopulation[i].profitFactor = 1.0;
      genePopulation[i].sharpeRatio = 0;
      genePopulation[i].maxDrawdown = 0;
      genePopulation[i].recoveryFactor = 0;
   }
}

//+------------------------------------------------------------------+
//| Extraer Features Avanzados (25 features)                          |
//+------------------------------------------------------------------+
void ExtractMarketFeaturesAdvanced(double &features[])
{
   ArrayResize(features, InputNeurons);
   
   double close = iClose(Symbol(), PERIOD_CURRENT, 0);
   double high = iHigh(Symbol(), PERIOD_CURRENT, 1);
   double low = iLow(Symbol(), PERIOD_CURRENT, 1);
   
   // 1. Precio normalizado
   features[0] = (close - low) / (high - low + 0.0001);
   
   // 2. ATR normalizado
   double atr[];
   ArraySetAsSeries(atr, true);
   CopyBuffer(atrHandle, 0, 0, 1, atr);
   features[1] = atr[0] / close;
   
   // 3. RSI
   double rsi[];
   ArraySetAsSeries(rsi, true);
   CopyBuffer(rsiHandle, 0, 0, 1, rsi);
   features[2] = rsi[0] / 100.0;
   
   // 4-5. MACD
   double macd_main[], macd_signal[];
   ArraySetAsSeries(macd_main, true);
   ArraySetAsSeries(macd_signal, true);
   CopyBuffer(macdHandle, 0, 0, 1, macd_main);
   CopyBuffer(macdHandle, 1, 0, 1, macd_signal);
   features[3] = macd_main[0] / close;
   features[4] = (macd_main[0] - macd_signal[0]) / close;
   
   // 6-7. Bollinger Bands
   double bb_upper[], bb_lower[], bb_middle[];
   ArraySetAsSeries(bb_upper, true);
   ArraySetAsSeries(bb_lower, true);
   ArraySetAsSeries(bb_middle, true);
   CopyBuffer(bbHandle, 0, 0, 1, bb_upper);
   CopyBuffer(bbHandle, 1, 0, 1, bb_middle);
   CopyBuffer(bbHandle, 2, 0, 1, bb_lower);
   features[5] = (close - bb_middle[0]) / (bb_upper[0] - bb_lower[0] + 0.0001);
   features[6] = (bb_upper[0] - bb_lower[0]) / bb_middle[0];
   
   // 8. ADX (fuerza de tendencia)
   double adx[];
   ArraySetAsSeries(adx, true);
   CopyBuffer(adxHandle, 0, 0, 1, adx);
   features[7] = adx[0] / 100.0;
   
   // 9-10. Stochastic
   double stoch_main[], stoch_signal[];
   ArraySetAsSeries(stoch_main, true);
   ArraySetAsSeries(stoch_signal, true);
   CopyBuffer(stochHandle, 0, 0, 1, stoch_main);
   CopyBuffer(stochHandle, 1, 0, 1, stoch_signal);
   features[8] = stoch_main[0] / 100.0;
   features[9] = stoch_signal[0] / 100.0;
   
   // 11. CCI
   double cci[];
   ArraySetAsSeries(cci, true);
   CopyBuffer(cciHandle, 0, 0, 1, cci);
   features[10] = (cci[0] + 200) / 400.0; // Normalizar [-200, 200] a [0, 1]
   
   // 12. Volumen relativo
   long volume[];
   ArraySetAsSeries(volume, true);
   CopyTickVolume(Symbol(), PERIOD_CURRENT, 0, 20, volume);
   double avgVol = 0;
   for(int i = 1; i < 20; i++) avgVol += volume[i];
   avgVol /= 19;
   features[11] = MathMin(volume[0] / (avgVol + 1), 3.0) / 3.0;
   
   // 13. Tendencia (MA)
   double ma[];
   ArraySetAsSeries(ma, true);
   CopyBuffer(maHandle, 0, 0, 1, ma);
   features[12] = (close - ma[0]) / close;
   
   // 14. Momentum
   double close5 = iClose(Symbol(), PERIOD_CURRENT, 5);
   features[13] = (close - close5) / close5;
   
   // 15-16. Hora y día
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   features[14] = dt.hour / 24.0;
   features[15] = dt.day_of_week / 7.0;
   
   // 17. Volatilidad reciente
   double highArr[], lowArr[];
   ArraySetAsSeries(highArr, true);
   ArraySetAsSeries(lowArr, true);
   CopyHigh(Symbol(), PERIOD_CURRENT, 1, 10, highArr);
   CopyLow(Symbol(), PERIOD_CURRENT, 1, 10, lowArr);
   double maxHigh = highArr[ArrayMaximum(highArr)];
   double minLow = lowArr[ArrayMinimum(lowArr)];
   features[16] = (maxHigh - minLow) / close;
   
   // 18. Posición en rango diario
   double dayHigh = iHigh(Symbol(), PERIOD_D1, 0);
   double dayLow = iLow(Symbol(), PERIOD_D1, 0);
   features[17] = (close - dayLow) / (dayHigh - dayLow + 0.0001);
   
   // 19. Sesión de trading
   features[18] = (dt.hour >= 9 && dt.hour <= 16) ? 1.0 : 0.0;
   
   // 20. Correlación SPX
   features[19] = (marketCorr.spxCorrelation + 1.0) / 2.0;
   
   // 21. VIX level
   features[20] = (marketCorr.vixCorrelation + 1.0) / 2.0;
   
   // 22. Patrón de velas detectado
   features[21] = (ArraySize(detectedPatterns) > 0) ? (detectedPatterns[0].isBullish ? 1.0 : 0.0) : 0.5;
   
   // 23. Perfil de volumen
   features[22] = CalculateVolumeProfile();
   
   // 24. Estructura de mercado (HH, HL, LH, LL)
   features[23] = AnalyzeMarketStructure();
   
   // 25. Momentum de 20 períodos
   double close20 = iClose(Symbol(), PERIOD_CURRENT, 20);
   features[24] = (close - close20) / close20;
}

//+------------------------------------------------------------------+
//| Forward Pass Red Neuronal (4 capas con Dropout)                  |
//+------------------------------------------------------------------+
void NeuralNetworkForward(double &inputs[], double &outputs[])
{
   ArrayCopy(neuralNet.activationInput, inputs);
   
   // Layer 1: Input -> Hidden1 con Dropout
   for(int i = 0; i < HiddenLayer1; i++)
   {
      double sum = neuralNet.biasHidden1[i];
      for(int j = 0; j < InputNeurons; j++)
         sum += neuralNet.activationInput[j] * neuralNet.weightsInput[j][i];
      neuralNet.activationHidden1[i] = LeakyReLU(sum);
   }
   
   // Layer 2: Hidden1 -> Hidden2
   for(int i = 0; i < HiddenLayer2; i++)
   {
      double sum = neuralNet.biasHidden2[i];
      for(int j = 0; j < HiddenLayer1; j++)
         sum += neuralNet.activationHidden1[j] * neuralNet.weightsHidden1[j][i];
      neuralNet.activationHidden2[i] = LeakyReLU(sum);
   }
   
   // Layer 3: Hidden2 -> Hidden3
   for(int i = 0; i < HiddenLayer3; i++)
   {
      double sum = neuralNet.biasHidden3[i];
      for(int j = 0; j < HiddenLayer2; j++)
         sum += neuralNet.activationHidden2[j] * neuralNet.weightsHidden2[j][i];
      neuralNet.activationHidden3[i] = LeakyReLU(sum);
   }
   
   // Layer 4: Hidden3 -> Output
   for(int i = 0; i < OutputNeurons; i++)
   {
      double sum = neuralNet.biasOutput[i];
      for(int j = 0; j < HiddenLayer3; j++)
         sum += neuralNet.activationHidden3[j] * neuralNet.weightsHidden3[j][i];
      neuralNet.activationOutput[i] = sum;
   }
   
   Softmax(neuralNet.activationOutput, outputs);
}

//+------------------------------------------------------------------+
double LeakyReLU(double x)
{
   return (x > 0) ? x : 0.01 * x;
}

//+------------------------------------------------------------------+
void Softmax(double &inputs[], double &outputs[])
{
   ArrayResize(outputs, OutputNeurons);
   double maxVal = inputs[ArrayMaximum(inputs)];
   double sum = 0;
   
   for(int i = 0; i < OutputNeurons; i++)
   {
      outputs[i] = MathExp(inputs[i] - maxVal);
      sum += outputs[i];
   }
   
   for(int i = 0; i < OutputNeurons; i++)
      outputs[i] /= (sum + 0.0001);
}

//+------------------------------------------------------------------+
//| Evaluar Entrada Avanzada con IA                                   |
//+------------------------------------------------------------------+
void EvaluateEntryAdvanced()
{
   double features[];
   ExtractMarketFeaturesAdvanced(features);
   
   double predictions[];
   NeuralNetworkForward(features, predictions);
   
   // predictions[0] = BUY, [1] = SELL, [2] = HOLD
   
   double confidence = MathMax(predictions[0], predictions[1]);
   double threshold = 0.60;  // Reducido de 0.65 a 0.60 para permitir más entradas
   
   // LOG: Mostrar predicciones en cada evaluación
   Print("📊 Predicciones IA - BUY: ", DoubleToString(predictions[0]*100,1), 
         "% | SELL: ", DoubleToString(predictions[1]*100,1),
         "% | HOLD: ", DoubleToString(predictions[2]*100,1), "%");
   
   // Sistema de alertas para alta probabilidad
   if(EnableAlerts && confidence >= HighProbabilityThreshold)
   {
      string direction = (predictions[0] > predictions[1]) ? "LONG" : "SHORT";
      string message = StringFormat("🎯 Oportunidad Alta Probabilidad: %s - Confianza: %.1f%%", 
                                    direction, confidence * 100);
      
      if(SendPushAlerts)
         SendNotification(message);
      
      if(SendEmailAlerts)
         SendMail("Trading Alert - " + Symbol(), message);
      
      Print(message);
   }
   
   // Verificar filtros de genes PRIMERO
   Print("\n🔍 === EVALUANDO CONDICIONES DE ENTRADA ===");
   
   if(!CheckGeneFilters())
   {
      Print("❌ Entrada rechazada por filtros de genes\n");
      return;
   }
   
   // Evaluar si hay señal de BUY
   if(predictions[0] > threshold && predictions[0] > predictions[1])
   {
      Print("\n🟢 SEÑAL LONG DETECTADA - Confianza: ", DoubleToString(predictions[0]*100, 1), "%");
      Print("   Umbral requerido: ", DoubleToString(threshold*100, 1), "%");
      
      if(VerifyMultiMarketConditions(true))
      {
         Print("\n✅ Todas las condiciones aprobadas - ABRIENDO POSICIÓN LONG\n");
         OpenLongPositionAdvanced(features, predictions[0]);
      }
      else
      {
         Print("\n❌ Entrada LONG rechazada por condiciones multi-mercado\n");
      }
   }
   // Evaluar si hay señal de SELL
   else if(predictions[1] > threshold && predictions[1] > predictions[0])
   {
      Print("\n🔴 SEÑAL SHORT DETECTADA - Confianza: ", DoubleToString(predictions[1]*100, 1), "%");
      Print("   Umbral requerido: ", DoubleToString(threshold*100, 1), "%");
      
      if(VerifyMultiMarketConditions(false))
      {
         Print("\n✅ Todas las condiciones aprobadas - ABRIENDO POSICIÓN SHORT\n");
         OpenShortPositionAdvanced(features, predictions[1]);
      }
      else
      {
         Print("\n❌ Entrada SHORT rechazada por condiciones multi-mercado\n");
      }
   }
   else
   {
      Print("⚪ No hay señal suficientemente fuerte (umbral: ", DoubleToString(threshold*100,1), "%)\n");
   }
}

//+------------------------------------------------------------------+
//| Verificar condiciones multi-mercado                               |
//+------------------------------------------------------------------+
bool VerifyMultiMarketConditions(bool isLong)
{
   if(!UseMultiMarketAnalysis)
   {
      Print("✅ Análisis multi-mercado desactivado - Condición aprobada");
      return true;
   }
   
   Print("🌍 Verificando condiciones multi-mercado...");
   
   // SPX correlación: SOLO bloquear si correlación es MUY fuerte (>0.85) y momentum contrario
   if(MathAbs(marketCorr.spxCorrelation) > 0.85)
   {
      double spxMomentum = GetSymbolMomentum(SPXSymbol);
      Print("   📈 Correlación SPX: ", DoubleToString(marketCorr.spxCorrelation, 3), 
            " | Momentum SPX: ", DoubleToString(spxMomentum*100, 2), "%");
      
      // Hacer filtro más permisivo: solo bloquear si momentum es FUERTEMENTE contrario
      if(isLong && spxMomentum < -0.01) // Aumentado de -0.005 a -0.01
      {
         Print("⛔ SPX cayendo fuertemente con correlación alta - Bloqueando LONG");
         return false;
      }
      if(!isLong && spxMomentum > 0.01) // Aumentado de 0.005 a 0.01
      {
         Print("⛔ SPX subiendo fuertemente con correlación alta - Bloqueando SHORT");
         return false;
      }
      Print("✅ Momentum SPX aceptable");
   }
   else
   {
      Print("✅ Correlación SPX no es crítica (", DoubleToString(marketCorr.spxCorrelation, 3), ")");
   }
   
   // VIX: NO bloquear, solo advertir
   if(marketCorr.vixCorrelation > 0.5)
   {
      Print("⚠️ VIX elevado - Precaución recomendada (pero permitiendo entrada)");
   }
   
   Print("✅ Todas las condiciones multi-mercado aprobadas");
   return true;
}

//+------------------------------------------------------------------+
double GetSymbolMomentum(string symbol)
{
   double close0 = iClose(symbol, PERIOD_CURRENT, 0);
   double close5 = iClose(symbol, PERIOD_CURRENT, 5);
   return (close0 - close5) / close5;
}

//+------------------------------------------------------------------+
//| Detectar Patrones de Velas                                        |
//+------------------------------------------------------------------+
void DetectCandlePatterns()
{
   ArrayResize(detectedPatterns, 0);
   
   double open0 = iOpen(Symbol(), PERIOD_CURRENT, 0);
   double close0 = iClose(Symbol(), PERIOD_CURRENT, 0);
   double high0 = iHigh(Symbol(), PERIOD_CURRENT, 0);
   double low0 = iLow(Symbol(), PERIOD_CURRENT, 0);
   
   double open1 = iOpen(Symbol(), PERIOD_CURRENT, 1);
   double close1 = iClose(Symbol(), PERIOD_CURRENT, 1);
   double high1 = iHigh(Symbol(), PERIOD_CURRENT, 1);
   double low1 = iLow(Symbol(), PERIOD_CURRENT, 1);
   
   double open2 = iOpen(Symbol(), PERIOD_CURRENT, 2);
   double close2 = iClose(Symbol(), PERIOD_CURRENT, 2);
   double high2 = iHigh(Symbol(), PERIOD_CURRENT, 2);
   double low2 = iLow(Symbol(), PERIOD_CURRENT, 2);
   
   double body0 = MathAbs(close0 - open0);
   double body1 = MathAbs(close1 - open1);
   double body2 = MathAbs(close2 - open2);
   
   // 1. Engulfing Bullish
   if(close1 < open1 && close0 > open0 && 
      open0 < close1 && close0 > open1)
   {
      AddPattern("Bullish Engulfing", true, 0.75);
   }
   
   // 2. Engulfing Bearish
   if(close1 > open1 && close0 < open0 && 
      open0 > close1 && close0 < open1)
   {
      AddPattern("Bearish Engulfing", false, 0.75);
   }
   
   // 3. Morning Star (Estrella de la Mañana)
   if(close2 < open2 && body1 < body2 * 0.3 && 
      close0 > open0 && close0 > (open2 + close2) / 2)
   {
      AddPattern("Morning Star", true, 0.80);
   }
   
   // 4. Evening Star (Estrella de la Tarde)
   if(close2 > open2 && body1 < body2 * 0.3 && 
      close0 < open0 && close0 < (open2 + close2) / 2)
   {
      AddPattern("Evening Star", false, 0.80);
   }
   
   // 5. Hammer (Martillo)
   double upperShadow0 = high0 - MathMax(open0, close0);
   double lowerShadow0 = MathMin(open0, close0) - low0;
   if(lowerShadow0 > body0 * 2 && upperShadow0 < body0 * 0.3)
   {
      AddPattern("Hammer", true, 0.65);
   }
   
   // 6. Shooting Star (Estrella Fugaz)
   if(upperShadow0 > body0 * 2 && lowerShadow0 < body0 * 0.3)
   {
      AddPattern("Shooting Star", false, 0.65);
   }
   
   // 7. Doji
   if(body0 < (high0 - low0) * 0.1)
   {
      AddPattern("Doji", true, 0.50); // Neutral, pero indica indecisión
   }
   
   // 8. Three White Soldiers
   if(close0 > open0 && close1 > open1 && close2 > open2 &&
      close0 > close1 && close1 > close2)
   {
      AddPattern("Three White Soldiers", true, 0.85);
   }
   
   // 9. Three Black Crows
   if(close0 < open0 && close1 < open1 && close2 < open2 &&
      close0 < close1 && close1 < close2)
   {
      AddPattern("Three Black Crows", false, 0.85);
   }
   
   // 10. Pin Bar
   double range0 = high0 - low0;
   if(lowerShadow0 > range0 * 0.6 && body0 < range0 * 0.3)
   {
      AddPattern("Bullish Pin Bar", true, 0.70);
   }
   if(upperShadow0 > range0 * 0.6 && body0 < range0 * 0.3)
   {
      AddPattern("Bearish Pin Bar", false, 0.70);
   }
   
   // Imprimir patrones detectados
   if(ArraySize(detectedPatterns) > 0)
   {
      for(int i = 0; i < ArraySize(detectedPatterns); i++)
      {
         Print("🕯️ Patrón detectado: ", detectedPatterns[i].name, 
               " (", detectedPatterns[i].isBullish ? "Alcista" : "Bajista", 
               ") - Confiabilidad: ", detectedPatterns[i].reliability * 100, "%");
      }
   }
}

//+------------------------------------------------------------------+
void AddPattern(string name, bool bullish, double reliability)
{
   int size = ArraySize(detectedPatterns);
   ArrayResize(detectedPatterns, size + 1);
   
   detectedPatterns[size].name = name;
   detectedPatterns[size].isBullish = bullish;
   detectedPatterns[size].reliability = reliability;
   detectedPatterns[size].detectedAt = TimeCurrent();
}

//+------------------------------------------------------------------+
//| Calcular Perfil de Volumen                                        |
//+------------------------------------------------------------------+
double CalculateVolumeProfile()
{
   long volumes[];
   double closes[];
   ArraySetAsSeries(volumes, true);
   ArraySetAsSeries(closes, true);
   
   CopyTickVolume(Symbol(), PERIOD_CURRENT, 0, 50, volumes);
   CopyClose(Symbol(), PERIOD_CURRENT, 0, 50, closes);
   
   // Dividir en 10 niveles de precio
   double minPrice = closes[ArrayMinimum(closes, 0, 50)];
   double maxPrice = closes[ArrayMaximum(closes, 0, 50)];
   double priceRange = maxPrice - minPrice;
   double levelSize = priceRange / 10;
   
   double levelVolumes[10];
   ArrayInitialize(levelVolumes, 0);
   
   // Distribuir volumen por niveles
   for(int i = 0; i < 50; i++)
   {
      int level = (int)MathMin((closes[i] - minPrice) / levelSize, 9);
      levelVolumes[level] += volumes[i];
   }
   
   // Encontrar POC (Point of Control - nivel con más volumen)
   int pocLevel = 0;
   double maxVolume = levelVolumes[0];
   for(int i = 1; i < 10; i++)
   {
      if(levelVolumes[i] > maxVolume)
      {
         maxVolume = levelVolumes[i];
         pocLevel = i;
      }
   }
   
   // Retornar posición relativa del precio actual vs POC
   double currentPrice = iClose(Symbol(), PERIOD_CURRENT, 0);
   double pocPrice = minPrice + (pocLevel * levelSize);
   
   return (currentPrice - pocPrice) / priceRange;
}

//+------------------------------------------------------------------+
//| Analizar Estructura de Mercado                                    |
//+------------------------------------------------------------------+
double AnalyzeMarketStructure()
{
   double highs[20], lows[20];
   ArraySetAsSeries(highs, true);
   ArraySetAsSeries(lows, true);
   
   CopyHigh(Symbol(), PERIOD_CURRENT, 0, 20, highs);
   CopyLow(Symbol(), PERIOD_CURRENT, 0, 20, lows);
   
   int higherHighs = 0;
   int lowerLows = 0;
   
   // Detectar HH (Higher Highs) y LL (Lower Lows)
   for(int i = 2; i < 18; i++)
   {
      // Higher High
      if(highs[i] > highs[i-1] && highs[i] > highs[i-2] &&
         highs[i] > highs[i+1] && highs[i] > highs[i+2])
      {
         if(i < 10 && highs[i] > highs[i+5])
            higherHighs++;
      }
      
      // Lower Low
      if(lows[i] < lows[i-1] && lows[i] < lows[i-2] &&
         lows[i] < lows[i+1] && lows[i] < lows[i+2])
      {
         if(i < 10 && lows[i] < lows[i+5])
            lowerLows++;
      }
   }
   
   // Retornar score: +1 = tendencia alcista, -1 = tendencia bajista, 0 = lateral
   if(higherHighs > lowerLows + 1)
      return 1.0; // Uptrend
   else if(lowerLows > higherHighs + 1)
      return 0.0; // Downtrend
   else
      return 0.5; // Lateral
}

//+------------------------------------------------------------------+
//| Actualizar Correlaciones de Mercado                               |
//+------------------------------------------------------------------+
void UpdateMarketCorrelations()
{
   // Calcular correlación con SPX
   marketCorr.spxCorrelation = CalculateCorrelation(Symbol(), SPXSymbol, 50);
   marketCorr.vixCorrelation = CalculateCorrelation(Symbol(), VIXSymbol, 50);
   marketCorr.goldCorrelation = CalculateCorrelation(Symbol(), GoldSymbol, 50);
   marketCorr.lastUpdate = TimeCurrent();
   
   Print("📊 Correlaciones actualizadas:");
   Print("   SPX: ", DoubleToString(marketCorr.spxCorrelation, 3));
   Print("   VIX: ", DoubleToString(marketCorr.vixCorrelation, 3));
   Print("   Gold: ", DoubleToString(marketCorr.goldCorrelation, 3));
}

//+------------------------------------------------------------------+
double CalculateCorrelation(string symbol1, string symbol2, int period)
{
   double prices1[], prices2[];
   ArraySetAsSeries(prices1, true);
   ArraySetAsSeries(prices2, true);
   
   if(CopyClose(symbol1, PERIOD_CURRENT, 0, period, prices1) != period)
      return 0;
   if(CopyClose(symbol2, PERIOD_CURRENT, 0, period, prices2) != period)
      return 0;
   
   // Calcular retornos
   double returns1[], returns2[];
   ArrayResize(returns1, period - 1);
   ArrayResize(returns2, period - 1);
   
   for(int i = 0; i < period - 1; i++)
   {
      returns1[i] = (prices1[i] - prices1[i + 1]) / prices1[i + 1];
      returns2[i] = (prices2[i] - prices2[i + 1]) / prices2[i + 1];
   }
   
   // Calcular correlación de Pearson
   double mean1 = 0, mean2 = 0;
   for(int i = 0; i < period - 1; i++)
   {
      mean1 += returns1[i];
      mean2 += returns2[i];
   }
   mean1 /= (period - 1);
   mean2 /= (period - 1);
   
   double covariance = 0, variance1 = 0, variance2 = 0;
   for(int i = 0; i < period - 1; i++)
   {
      double diff1 = returns1[i] - mean1;
      double diff2 = returns2[i] - mean2;
      covariance += diff1 * diff2;
      variance1 += diff1 * diff1;
      variance2 += diff2 * diff2;
   }
   
   double correlation = covariance / (MathSqrt(variance1 * variance2) + 0.0001);
   return correlation;
}

//+------------------------------------------------------------------+
//| Abrir Posición LONG Avanzada                                      |
//+------------------------------------------------------------------+
void OpenLongPositionAdvanced(double &features[], double confidence)
{
   double ask = SymbolInfoDouble(Symbol(), SYMBOL_ASK);
   double lotSize = CalculateLotSizeAdvanced(confidence);
   
   entryPrice = ask;
   
   // Stop Loss Dinámico basado en ATR
   if(UseDynamicStop)
   {
      double atr[];
      ArraySetAsSeries(atr, true);
      CopyBuffer(atrHandle, 0, 0, 1, atr);
      stopPrice = entryPrice - (atr[0] * VolatilityMultiplier * currentGene.dynamicStopMultiplier);
   }
   else
   {
      stopPrice = entryPrice - (currentGene.stopLossMultiplier * 10);
   }
   
   // Stop en estructura de mercado
   if(UseStructureStop)
   {
      double structureStop = FindNearestSupportLevel();
      if(structureStop > 0 && structureStop < stopPrice)
         stopPrice = structureStop - 2; // 2 puntos debajo del soporte
   }
   
   tp1Price = entryPrice + ((entryPrice - stopPrice) * currentGene.takeProfitMultiplier1);
   tp2Price = entryPrice + ((entryPrice - stopPrice) * currentGene.takeProfitMultiplier2);
   
   if(trade.Buy(lotSize, Symbol(), 0, stopPrice, tp2Price, "AI Long"))
   {
      positionTicket = trade.ResultOrder();
      tp1Hit = false;
      tradeEntryTime = TimeCurrent();
      
      SaveTradeToMemory(1, features, confidence);
      
      string message = StringFormat("🟢 LONG - Confianza: %.1f%% | Lote: %.2f | SL: %.2f | TP1: %.2f | TP2: %.2f",
                                    confidence * 100, lotSize, stopPrice, tp1Price, tp2Price);
      Print(message);
      
      if(EnableAlerts && SendPushAlerts)
         SendNotification(message);
   }
}

//+------------------------------------------------------------------+
//| Abrir Posición SHORT Avanzada                                     |
//+------------------------------------------------------------------+
void OpenShortPositionAdvanced(double &features[], double confidence)
{
   double bid = SymbolInfoDouble(Symbol(), SYMBOL_BID);
   double lotSize = CalculateLotSizeAdvanced(confidence);
   
   entryPrice = bid;
   
   if(UseDynamicStop)
   {
      double atr[];
      ArraySetAsSeries(atr, true);
      CopyBuffer(atrHandle, 0, 0, 1, atr);
      stopPrice = entryPrice + (atr[0] * VolatilityMultiplier * currentGene.dynamicStopMultiplier);
   }
   else
   {
      stopPrice = entryPrice + (currentGene.stopLossMultiplier * 10);
   }
   
   if(UseStructureStop)
   {
      double structureStop = FindNearestResistanceLevel();
      if(structureStop > 0 && structureStop > stopPrice)
         stopPrice = structureStop + 2; // 2 puntos arriba de la resistencia
   }
   
   tp1Price = entryPrice - ((stopPrice - entryPrice) * currentGene.takeProfitMultiplier1);
   tp2Price = entryPrice - ((stopPrice - entryPrice) * currentGene.takeProfitMultiplier2);
   
   if(trade.Sell(lotSize, Symbol(), 0, stopPrice, tp2Price, "AI Short"))
   {
      positionTicket = trade.ResultOrder();
      tp1Hit = false;
      tradeEntryTime = TimeCurrent();
      
      SaveTradeToMemory(-1, features, confidence);
      
      string message = StringFormat("🔴 SHORT - Confianza: %.1f%% | Lote: %.2f | SL: %.2f | TP1: %.2f | TP2: %.2f",
                                    confidence * 100, lotSize, stopPrice, tp1Price, tp2Price);
      Print(message);
      
      if(EnableAlerts && SendPushAlerts)
         SendNotification(message);
   }
}

//+------------------------------------------------------------------+
double FindNearestSupportLevel()
{
   double lows[];
   ArraySetAsSeries(lows, true);
   CopyLow(Symbol(), PERIOD_CURRENT, 1, 50, lows);
   
   double currentPrice = iClose(Symbol(), PERIOD_CURRENT, 0);
   double nearestSupport = 0;
   
   for(int i = 5; i < 45; i++)
   {
      // Buscar swing low
      if(lows[i] < lows[i-1] && lows[i] < lows[i-2] &&
         lows[i] < lows[i+1] && lows[i] < lows[i+2] &&
         lows[i] < currentPrice)
      {
         if(nearestSupport == 0 || lows[i] > nearestSupport)
            nearestSupport = lows[i];
      }
   }
   
   return nearestSupport;
}

//+------------------------------------------------------------------+
double FindNearestResistanceLevel()
{
   double highs[];
   ArraySetAsSeries(highs, true);
   CopyHigh(Symbol(), PERIOD_CURRENT, 1, 50, highs);
   
   double currentPrice = iClose(Symbol(), PERIOD_CURRENT, 0);
   double nearestResistance = 999999;
   
   for(int i = 5; i < 45; i++)
   {
      // Buscar swing high
      if(highs[i] > highs[i-1] && highs[i] > highs[i-2] &&
         highs[i] > highs[i+1] && highs[i] > highs[i+2] &&
         highs[i] > currentPrice)
      {
         if(highs[i] < nearestResistance)
            nearestResistance = highs[i];
      }
   }
   
   return (nearestResistance < 999999) ? nearestResistance : 0;
}

//+------------------------------------------------------------------+
double CalculateLotSizeAdvanced(double confidence)
{
   double balance = AccountInfoDouble(ACCOUNT_BALANCE);
   double riskAmount = balance * (RiskPercentage / 100.0);
   
   // Ajustar riesgo según confianza de la IA
   riskAmount *= (0.7 + confidence * 0.6); // Riesgo entre 70% y 130% según confianza
   
   // Ajustar por agresividad del gen
   riskAmount *= currentGene.aggressiveness;
   
   double stopDistance = MathAbs(entryPrice - stopPrice) * 20; // $20 por punto
   double size = riskAmount / stopDistance;
   
   size = MathMax(size, SymbolInfoDouble(Symbol(), SYMBOL_VOLUME_MIN));
   size = MathMin(size, 5.0);
   
   return NormalizeDouble(size, 2);
}

//+------------------------------------------------------------------+
//| Gestión Avanzada de Posición                                      |
//+------------------------------------------------------------------+
void ManagePositionAdvanced()
{
   if(!PositionSelectByTicket(positionTicket))
      return;
   
   double currentPrice = (PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY) ?
                         SymbolInfoDouble(Symbol(), SYMBOL_BID) :
                         SymbolInfoDouble(Symbol(), SYMBOL_ASK);
   
   // Stop por tiempo
   if(UseTimeBasedStop)
   {
      int minutesInTrade = (int)((TimeCurrent() - tradeEntryTime) / 60);
      if(minutesInTrade >= currentGene.timeBasedStopMinutes)
      {
         ClosePosition("Time-based stop");
         return;
      }
   }
   
   // Cierre parcial en TP1
   if(!tp1Hit)
   {
      bool hitTP1 = false;
      if(PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY && currentPrice >= tp1Price)
         hitTP1 = true;
      else if(PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_SELL && currentPrice <= tp1Price)
         hitTP1 = true;
      
      if(hitTP1)
      {
         double volume = PositionGetDouble(POSITION_VOLUME);
         double closeVol = volume * (currentGene.partialClosePercent / 100.0);
         closeVol = NormalizeDouble(closeVol, 2);
         
         if(closeVol >= SymbolInfoDouble(Symbol(), SYMBOL_VOLUME_MIN))
         {
            if(trade.PositionClosePartial(positionTicket, closeVol))
            {
               tp1Hit = true;
               trade.PositionModify(positionTicket, entryPrice, tp2Price);
               Print("✅ TP1 alcanzado - ", currentGene.partialClosePercent, "% cerrado - Stop a BE");
               
               if(EnableAlerts && SendPushAlerts)
                  SendNotification("✅ TP1 alcanzado - Posición protegida");
            }
         }
      }
   }
   
   // Trailing stop dinámico
   if(tp1Hit && UseDynamicStop)
   {
      double profitPoints = 0;
      if(PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY)
         profitPoints = currentPrice - entryPrice;
      else
         profitPoints = entryPrice - currentPrice;
      
      double atr[];
      ArraySetAsSeries(atr, true);
      CopyBuffer(atrHandle, 0, 0, 1, atr);
      double trailDistance = atr[0] * VolatilityMultiplier;
      
      if(profitPoints > trailDistance * 2)
      {
         double newStop = 0;
         if(PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY)
         {
            newStop = currentPrice - trailDistance;
            if(newStop > stopPrice)
            {
               stopPrice = newStop;
               trade.PositionModify(positionTicket, stopPrice, tp2Price);
               Print("🎯 Trailing stop: ", stopPrice);
            }
         }
         else
         {
            newStop = currentPrice + trailDistance;
            if(newStop < stopPrice)
            {
               stopPrice = newStop;
               trade.PositionModify(positionTicket, stopPrice, tp2Price);
               Print("🎯 Trailing stop: ", stopPrice);
            }
         }
      }
   }
}

//+------------------------------------------------------------------+
void SaveTradeToMemory(int direction, double &features[], double confidence)
{
   int size = ArraySize(tradeHistory);
   ArrayResize(tradeHistory, size + 1);
   
   tradeHistory[size].timestamp = TimeCurrent();
   tradeHistory[size].entryPrice = entryPrice;
   tradeHistory[size].direction = direction;
   ArrayCopy(tradeHistory[size].marketFeatures, features);
   
   double atr[];
   ArraySetAsSeries(atr, true);
   CopyBuffer(atrHandle, 0, 0, 1, atr);
   tradeHistory[size].atrAtEntry = atr[0];
   tradeHistory[size].volatilityAtEntry = confidence;
   
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   tradeHistory[size].hourOfDay = dt.hour;
   tradeHistory[size].dayOfWeek = dt.day_of_week;
   
   tradeHistory[size].correlationSPX = marketCorr.spxCorrelation;
   tradeHistory[size].correlationVIX = marketCorr.vixCorrelation;
   
   if(ArraySize(detectedPatterns) > 0)
      tradeHistory[size].candlePattern = detectedPatterns[0].name;
   else
      tradeHistory[size].candlePattern = "None";
   
   tradeHistory[size].volumeProfile = CalculateVolumeProfile();
   tradeHistory[size].marketStructure = AnalyzeMarketStructure();
}

//+------------------------------------------------------------------+
bool CheckGeneFilters()
{
   // Verificar filtro de ATR (si está activado)
   if(UseATRFilter)
   {
      double atr[];
      ArraySetAsSeries(atr, true);
      CopyBuffer(atrHandle, 0, 0, 1, atr);
      
      double minRequired = currentGene.minRange * currentGene.atrMultiplier;
      
      // LOG: Verificar filtro de ATR
      if(atr[0] < minRequired)
      {
         Print("⛔ Filtro ATR: ATR actual ", DoubleToString(atr[0], 5), 
               " < requerido ", DoubleToString(minRequired, 5), " - ENTRADA BLOQUEADA");
         Print("   💡 Consejo: Puedes desactivar UseATRFilter en los parámetros del EA");
         return false;
      }
      else
      {
         Print("✅ Filtro ATR aprobado: ", DoubleToString(atr[0], 5), " >= ", DoubleToString(minRequired, 5));
      }
   }
   else
   {
      Print("⚠️ Filtro ATR DESACTIVADO - saltando verificación");
   }
   
   // Verificar límite de trades diarios (si está activado)
   if(UseTradesPerDayLimit)
   {
      int tradesToday = CountTradesToday();
      
      // LOG: Verificar límite de trades diarios
      if(tradesToday >= currentGene.maxTradesPerDay)
      {
         Print("⛔ Filtro Trades Diarios: Ya se ejecutaron ", tradesToday, 
               " de ", currentGene.maxTradesPerDay, " trades hoy - ENTRADA BLOQUEADA");
         Print("   💡 Consejo: Puedes desactivar UseTradesPerDayLimit en los parámetros del EA");
         return false;
      }
      else
      {
         Print("✅ Filtro Trades Diarios aprobado: ", tradesToday, "/", currentGene.maxTradesPerDay);
      }
   }
   else
   {
      Print("⚠️ Filtro Trades Diarios DESACTIVADO - sin límite de trades");
   }
   
   Print("✅ Todos los filtros de genes aprobados");
   return true;
}

//+------------------------------------------------------------------+
int CountTradesToday()
{
   int count = 0;
   datetime dayStart = iTime(Symbol(), PERIOD_D1, 0);
   
   for(int i = ArraySize(tradeHistory) - 1; i >= 0; i--)
   {
      if(tradeHistory[i].timestamp >= dayStart)
         count++;
      else
         break;
   }
   
   return count;
}

//+------------------------------------------------------------------+
void ClosePosition(string reason)
{
   if(PositionSelectByTicket(positionTicket))
   {
      trade.PositionClose(positionTicket);
      Print("❌ Posición cerrada: ", reason);
      
      if(EnableAlerts && SendPushAlerts)
         SendNotification("❌ Posición cerrada: " + reason);
   }
}

void SaveNeuralNetwork()
{
   // Guardar pesos de la red neuronal para persistencia
   int handle = FileOpen("AI_Ultimate_NeuralNet.bin", FILE_WRITE | FILE_BIN);
   if(handle == INVALID_HANDLE) return;
   
   // Guardar dimensiones
   FileWriteInteger(handle, InputNeurons);
   FileWriteInteger(handle, HiddenLayer1);
   FileWriteInteger(handle, HiddenLayer2);
   FileWriteInteger(handle, HiddenLayer3);
   
   // Guardar pesos Input -> Hidden1
   for(int i = 0; i < InputNeurons; i++)
      for(int j = 0; j < HiddenLayer1; j++)
         FileWriteDouble(handle, neuralNet.weightsInput[i][j]);
   
   // Guardar pesos Hidden1 -> Hidden2
   for(int i = 0; i < HiddenLayer1; i++)
      for(int j = 0; j < HiddenLayer2; j++)
         FileWriteDouble(handle, neuralNet.weightsHidden1[i][j]);
   
   // Guardar pesos Hidden2 -> Hidden3
   for(int i = 0; i < HiddenLayer2; i++)
      for(int j = 0; j < HiddenLayer3; j++)
         FileWriteDouble(handle, neuralNet.weightsHidden2[i][j]);
   
   // Guardar pesos Hidden3 -> Output
   for(int i = 0; i < HiddenLayer3; i++)
      for(int j = 0; j < OutputNeurons; j++)
         FileWriteDouble(handle, neuralNet.weightsHidden3[i][j]);
   
   // Guardar bias
   for(int i = 0; i < HiddenLayer1; i++)
      FileWriteDouble(handle, neuralNet.biasHidden1[i]);
   for(int i = 0; i < HiddenLayer2; i++)
      FileWriteDouble(handle, neuralNet.biasHidden2[i]);
   for(int i = 0; i < HiddenLayer3; i++)
      FileWriteDouble(handle, neuralNet.biasHidden3[i]);
   for(int i = 0; i < OutputNeurons; i++)
      FileWriteDouble(handle, neuralNet.biasOutput[i]);
   
   FileClose(handle);
   Print("💾 Red Neuronal guardada");
}

//+------------------------------------------------------------------+
void LoadNeuralNetwork()
{
   int handle = FileOpen("AI_Ultimate_NeuralNet.bin", FILE_READ | FILE_BIN);
   if(handle == INVALID_HANDLE) 
   {
      Print("⚠️ No hay red neuronal guardada - Iniciando nueva");
      return;
   }
   
   // Leer dimensiones
   int inputSize = FileReadInteger(handle);
   int hidden1 = FileReadInteger(handle);
   int hidden2 = FileReadInteger(handle);
   int hidden3 = FileReadInteger(handle);
   
   // Verificar compatibilidad
   if(inputSize != InputNeurons || hidden1 != HiddenLayer1 || 
      hidden2 != HiddenLayer2 || hidden3 != HiddenLayer3)
   {
      FileClose(handle);
      Print("⚠️ Arquitectura incompatible - Reiniciando red");
      return;
   }
   
   // Cargar pesos Input -> Hidden1
   for(int i = 0; i < InputNeurons; i++)
      for(int j = 0; j < HiddenLayer1; j++)
         neuralNet.weightsInput[i][j] = FileReadDouble(handle);
   
   // Cargar pesos Hidden1 -> Hidden2
   for(int i = 0; i < HiddenLayer1; i++)
      for(int j = 0; j < HiddenLayer2; j++)
         neuralNet.weightsHidden1[i][j] = FileReadDouble(handle);
   
   // Cargar pesos Hidden2 -> Hidden3
   for(int i = 0; i < HiddenLayer2; i++)
      for(int j = 0; j < HiddenLayer3; j++)
         neuralNet.weightsHidden2[i][j] = FileReadDouble(handle);
   
   // Cargar pesos Hidden3 -> Output
   for(int i = 0; i < HiddenLayer3; i++)
      for(int j = 0; j < OutputNeurons; j++)
         neuralNet.weightsHidden3[i][j] = FileReadDouble(handle);
   
   // Cargar bias
   for(int i = 0; i < HiddenLayer1; i++)
      neuralNet.biasHidden1[i] = FileReadDouble(handle);
   for(int i = 0; i < HiddenLayer2; i++)
      neuralNet.biasHidden2[i] = FileReadDouble(handle);
   for(int i = 0; i < HiddenLayer3; i++)
      neuralNet.biasHidden3[i] = FileReadDouble(handle);
   for(int i = 0; i < OutputNeurons; i++)
      neuralNet.biasOutput[i] = FileReadDouble(handle);
   
   FileClose(handle);
   Print("✅ Red Neuronal cargada");
}

//+------------------------------------------------------------------+
//| Ciclo de Aprendizaje Completo                                     |
//+------------------------------------------------------------------+
void PerformLearning()
{
   Print("🧠 === CICLO DE APRENDIZAJE INICIADO ===");
   
   TrainNeuralNetworkAdvanced();
   EvolveGenePopulation();
   
   Gene bestGene = SelectBestGene();
   
   if(bestGene.fitness > currentGene.fitness * 1.08) // 8% mejor
   {
      Print("🎯 ¡Nuevo gen superior! Fitness: ", DoubleToString(bestGene.fitness, 2),
            " vs anterior: ", DoubleToString(currentGene.fitness, 2));
      currentGene = bestGene;
      currentGeneration++;
   }
   
   AnalyzeSuccessPatternsAdvanced();
   
   Print("✅ Aprendizaje completado - Gen: ", currentGeneration,
         " | WR: ", DoubleToString(GetCurrentWinRate(), 1), "%",
         " | PF: ", DoubleToString(GetCurrentProfitFactor(), 2));
}

//+------------------------------------------------------------------+
void TrainNeuralNetworkAdvanced()
{
   int historySize = ArraySize(tradeHistory);
   if(historySize < 15) return;
   
   Print("📚 Entrenando red neuronal (4 capas)...");
   
   int trainSize = MathMin(historySize, LearningMemory);
   double totalError = 0;
   
   for(int epoch = 0; epoch < 8; epoch++)
   {
      totalError = 0;
      int correctPredictions = 0;
      
      for(int i = historySize - trainSize; i < historySize; i++)
      {
         double inputs[];
         ArrayCopy(inputs, tradeHistory[i].marketFeatures);
         
         double target[3];
         ArrayInitialize(target, 0);
         
         if(tradeHistory[i].wasWinner)
         {
            if(tradeHistory[i].direction == 1)
               target[0] = 1.0;
            else
               target[1] = 1.0;
         }
         else
         {
            target[2] = 0.8;
            if(tradeHistory[i].direction == 1)
               target[1] = 0.2;
            else
               target[0] = 0.2;
         }
         
         double outputs[];
         NeuralNetworkForward(inputs, outputs);
         
         // Calcular error
         double error = 0;
         for(int j = 0; j < OutputNeurons; j++)
            error += MathPow(target[j] - outputs[j], 2);
         totalError += error;
         
         // Verificar predicción correcta
         int predictedClass = ArrayMaximum(outputs);
         int targetClass = ArrayMaximum(target);
         if(predictedClass == targetClass)
            correctPredictions++;
         
         BackpropagateAdvanced(inputs, target, outputs);
      }
      
      if(epoch % 2 == 0)
      {
         double accuracy = (double)correctPredictions / trainSize * 100;
         Print("   Época ", epoch + 1, " | Error: ", DoubleToString(totalError / trainSize, 6),
               " | Precisión: ", DoubleToString(accuracy, 1), "%");
      }
   }
}

//+------------------------------------------------------------------+
void BackpropagateAdvanced(double &inputs[], double &target[], double &outputs[])
{
   double outputGradients[3];
   for(int i = 0; i < OutputNeurons; i++)
      outputGradients[i] = target[i] - outputs[i];
   
   // Actualizar pesos Hidden3 -> Output
   for(int i = 0; i < HiddenLayer3; i++)
   {
      for(int j = 0; j < OutputNeurons; j++)
      {
         double delta = LearningRateNN * outputGradients[j] * neuralNet.activationHidden3[i];
         neuralNet.weightsHidden3[i][j] += delta;
      }
   }
   
   for(int i = 0; i < OutputNeurons; i++)
      neuralNet.biasOutput[i] += LearningRateNN * outputGradients[i];
   
   // Backprop a Hidden3
   double hidden3Gradients[20];
   for(int i = 0; i < HiddenLayer3; i++)
   {
      double sum = 0;
      for(int j = 0; j < OutputNeurons; j++)
         sum += outputGradients[j] * neuralNet.weightsHidden3[i][j];
      hidden3Gradients[i] = sum * (neuralNet.activationHidden3[i] > 0 ? 1 : 0.01);
   }
   
   // Actualizar Hidden2 -> Hidden3
   for(int i = 0; i < HiddenLayer2; i++)
   {
      for(int j = 0; j < HiddenLayer3; j++)
      {
         double delta = LearningRateNN * hidden3Gradients[j] * neuralNet.activationHidden2[i];
         neuralNet.weightsHidden2[i][j] += delta;
      }
   }
   
   // Backprop a Hidden2
   double hidden2Gradients[30];
   for(int i = 0; i < HiddenLayer2; i++)
   {
      double sum = 0;
      for(int j = 0; j < HiddenLayer3; j++)
         sum += hidden3Gradients[j] * neuralNet.weightsHidden2[i][j];
      hidden2Gradients[i] = sum * (neuralNet.activationHidden2[i] > 0 ? 1 : 0.01);
   }
   
   // Actualizar Hidden1 -> Hidden2
   for(int i = 0; i < HiddenLayer1; i++)
   {
      for(int j = 0; j < HiddenLayer2; j++)
      {
         double delta = LearningRateNN * hidden2Gradients[j] * neuralNet.activationHidden1[i];
         neuralNet.weightsHidden1[i][j] += delta;
      }
   }
}

//+------------------------------------------------------------------+
void EvolveGenePopulation()
{
   Print("🧬 Evolucionando genes...");
   
   UpdateGenesFitness();
   SortGenesByFitness();
   
   int eliteCount = (int)(GenerationSize * ElitismRate);
   Gene newPopulation[];
   ArrayResize(newPopulation, GenerationSize);
   
   for(int i = 0; i < eliteCount; i++)
      newPopulation[i] = genePopulation[i];
   
   for(int i = eliteCount; i < GenerationSize; i++)
   {
      int parent1 = MathRand() % eliteCount;
      int parent2 = MathRand() % eliteCount;
      
      newPopulation[i] = Crossover(genePopulation[parent1], genePopulation[parent2]);
      
      if((MathRand() / 32768.0) < MutationRate)
         Mutate(newPopulation[i]);
   }
   
   ArrayCopy(genePopulation, newPopulation);
   
   Print("   Elite: ", eliteCount, " | Nuevos: ", GenerationSize - eliteCount,
         " | Mejor fitness: ", DoubleToString(genePopulation[0].fitness, 2));
}

//+------------------------------------------------------------------+
void UpdateGenesFitness()
{
   int historySize = ArraySize(tradeHistory);
   if(historySize < 5) return;
   
   for(int g = 0; g < GenerationSize; g++)
   {
      double profit = 0, loss = 0;
      int wins = 0, losses = 0, trades = 0;
      double returns[];
      
      int evalSize = MathMin(historySize, 60);
      
      for(int i = historySize - evalSize; i < historySize; i++)
      {
         if(EvaluateGeneAgainstTrade(genePopulation[g], tradeHistory[i]))
         {
            trades++;
            if(tradeHistory[i].wasWinner)
            {
               wins++;
               profit += tradeHistory[i].profit;
            }
            else
            {
               losses++;
               loss += MathAbs(tradeHistory[i].profit);
            }
            
            ArrayResize(returns, trades);
            returns[trades - 1] = tradeHistory[i].profit;
         }
      }
      
      if(trades > 0)
      {
         genePopulation[g].tradesCount = trades;
         genePopulation[g].winRate = (double)wins / trades * 100;
         genePopulation[g].profitFactor = (loss > 0) ? profit / loss : 2.5;
         genePopulation[g].sharpeRatio = CalculateSharpeRatio(returns);
         
         double netProfit = profit - loss;
         double winRateScore = genePopulation[g].winRate / 100.0;
         double pfScore = MathMin(genePopulation[g].profitFactor / 3.0, 1.0);
         double sharpeScore = MathMin(MathAbs(genePopulation[g].sharpeRatio) / 2.0, 1.0);
         double tradeScore = MathMin(trades / 30.0, 1.0);
         
         genePopulation[g].fitness = netProfit * 0.35 +
                                     winRateScore * 120 * 0.25 +
                                     pfScore * 80 * 0.20 +
                                     sharpeScore * 60 * 0.15 +
                                     tradeScore * 40 * 0.05;
      }
      else
      {
         genePopulation[g].fitness = -15;
      }
   }
}

//+------------------------------------------------------------------+
double CalculateSharpeRatio(double &returns[])
{
   int size = ArraySize(returns);
   if(size < 2) return 0;
   
   double mean = 0;
   for(int i = 0; i < size; i++)
      mean += returns[i];
   mean /= size;
   
   double variance = 0;
   for(int i = 0; i < size; i++)
      variance += MathPow(returns[i] - mean, 2);
   variance /= size;
   
   double stdDev = MathSqrt(variance);
   
   return (stdDev > 0) ? mean / stdDev : 0;
}

//+------------------------------------------------------------------+
bool EvaluateGeneAgainstTrade(Gene &gene, TradeMemory &tradeData)
{
   if(tradeData.atrAtEntry < gene.minRange * gene.atrMultiplier)
      return false;
   
   if(tradeData.hourOfDay < 8 || tradeData.hourOfDay > 18)
      return false;
   
   return true;
}

//+------------------------------------------------------------------+
void SortGenesByFitness()
{
   for(int i = 0; i < GenerationSize - 1; i++)
   {
      for(int j = 0; j < GenerationSize - i - 1; j++)
      {
         if(genePopulation[j].fitness < genePopulation[j + 1].fitness)
         {
            Gene temp = genePopulation[j];
            genePopulation[j] = genePopulation[j + 1];
            genePopulation[j + 1] = temp;
         }
      }
   }
}

//+------------------------------------------------------------------+
Gene SelectBestGene()
{
   if(ArraySize(genePopulation) == 0)
   {
      Gene defaultGene;
      defaultGene.lookbackPeriod = 5;
      defaultGene.fitness = 0;
      return defaultGene;
   }
   
   SortGenesByFitness();
   return genePopulation[0];
}

//+------------------------------------------------------------------+
Gene Crossover(Gene &p1, Gene &p2)
{
   Gene child;
   
   child.lookbackPeriod = (MathRand() % 2 == 0) ? p1.lookbackPeriod : p2.lookbackPeriod;
   child.minRange = (p1.minRange + p2.minRange) / 2.0;
   child.stopLossMultiplier = (MathRand() % 2 == 0) ? p1.stopLossMultiplier : p2.stopLossMultiplier;
   child.takeProfitMultiplier1 = (p1.takeProfitMultiplier1 + p2.takeProfitMultiplier1) / 2.0;
   child.takeProfitMultiplier2 = (p1.takeProfitMultiplier2 + p2.takeProfitMultiplier2) / 2.0;
   child.partialClosePercent = (p1.partialClosePercent + p2.partialClosePercent) / 2.0;
   child.atrPeriod = (MathRand() % 2 == 0) ? p1.atrPeriod : p2.atrPeriod;
   child.atrMultiplier = (p1.atrMultiplier + p2.atrMultiplier) / 2.0;
   child.maPeriod = (MathRand() % 2 == 0) ? p1.maPeriod : p2.maPeriod;
   child.volumeMultiplier = (p1.volumeMultiplier + p2.volumeMultiplier) / 2.0;
   child.aggressiveness = (p1.aggressiveness + p2.aggressiveness) / 2.0;
   child.maxTradesPerDay = (MathRand() % 2 == 0) ? p1.maxTradesPerDay : p2.maxTradesPerDay;
   child.dynamicStopMultiplier = (p1.dynamicStopMultiplier + p2.dynamicStopMultiplier) / 2.0;
   child.timeBasedStopMinutes = (MathRand() % 2 == 0) ? p1.timeBasedStopMinutes : p2.timeBasedStopMinutes;
   
   child.fitness = 0;
   child.tradesCount = 0;
   
   return child;
}

//+------------------------------------------------------------------+
void Mutate(Gene &gene)
{
   int mutationType = MathRand() % 14;
   double mutationFactor = 0.8 + (MathRand() / 32768.0) * 0.4;
   
   switch(mutationType)
   {
      case 0: gene.lookbackPeriod = 3 + MathRand() % 18; break;
      case 1: gene.minRange *= mutationFactor; break;
      case 2: gene.stopLossMultiplier *= mutationFactor; break;
      case 3: gene.takeProfitMultiplier1 *= mutationFactor; break;
      case 4: gene.takeProfitMultiplier2 *= mutationFactor; break;
      case 5: gene.partialClosePercent = 25 + MathRand() % 51; break;
      case 6: gene.atrPeriod = 7 + MathRand() % 24; break;
      case 7: gene.atrMultiplier *= mutationFactor; break;
      case 8: gene.maPeriod = 20 + MathRand() % 181; break;
      case 9: gene.volumeMultiplier *= mutationFactor; break;
      case 10: gene.aggressiveness *= mutationFactor; break;
      case 11: gene.maxTradesPerDay = 1 + MathRand() % 6; break;
      case 12: gene.dynamicStopMultiplier *= mutationFactor; break;
      case 13: gene.timeBasedStopMinutes = 30 + MathRand() % 211; break;
   }
}

//+------------------------------------------------------------------+
void AnalyzeSuccessPatternsAdvanced()
{
   int historySize = ArraySize(tradeHistory);
   if(historySize < 25) return;
   
   int analyzeSize = MathMin(historySize, 75);
   int wins = 0, losses = 0;
   
   double avgWinHour = 0, avgLossHour = 0;
   int winHourCount = 0, lossHourCount = 0;
   
   double avgWinATR = 0, avgLossATR = 0;
   int winATRCount = 0, lossATRCount = 0;
   
   string mostProfitablePattern = "";
   double patternProfit = 0;
   
   for(int i = historySize - analyzeSize; i < historySize; i++)
   {
      if(tradeHistory[i].wasWinner)
      {
         wins++;
         avgWinHour += tradeHistory[i].hourOfDay;
         winHourCount++;
         avgWinATR += tradeHistory[i].atrAtEntry;
         winATRCount++;
      }
      else
      {
         losses++;
         avgLossHour += tradeHistory[i].hourOfDay;
         lossHourCount++;
         avgLossATR += tradeHistory[i].atrAtEntry;
         lossATRCount++;
      }
   }
   
   if(winHourCount > 0) avgWinHour /= winHourCount;
   if(lossHourCount > 0) avgLossHour /= lossHourCount;
   if(winATRCount > 0) avgWinATR /= winATRCount;
   if(lossATRCount > 0) avgLossATR /= lossATRCount;
   
   Print("📊 === ANÁLISIS DE PATRONES ===");
   Print("   Últimos ", analyzeSize, " trades | WR: ", DoubleToString((double)wins/analyzeSize*100, 1), "%");
   Print("   Hora óptima trades ganadores: ", (int)avgWinHour, ":00");
   Print("   ATR promedio en wins: ", DoubleToString(avgWinATR, 2));
   Print("   Correlación SPX actual: ", DoubleToString(marketCorr.spxCorrelation, 3));
}

//+------------------------------------------------------------------+
void OnNewDay()
{
   startDayBalance = AccountInfoDouble(ACCOUNT_BALANCE);
   dailyPnL = 0;
   
   double currentBalance = AccountInfoDouble(ACCOUNT_BALANCE);
   if(currentBalance > peakBalance)
      peakBalance = currentBalance;
   
   double drawdown = (peakBalance - currentBalance) / peakBalance * 100;
   if(drawdown > maxDrawdown)
      maxDrawdown = drawdown;
   
   Print("📅 === NUEVO DÍA ===");
   Print("   Balance: $", currentBalance);
   Print("   Generación: ", currentGeneration);
   Print("   Fitness actual: ", DoubleToString(currentGene.fitness, 2));
   Print("   Max Drawdown: ", DoubleToString(maxDrawdown, 2), "%");
}

//+------------------------------------------------------------------+
double GetCurrentWinRate()
{
   if(totalWins + totalLosses == 0) return 0;
   return (double)totalWins / (totalWins + totalLosses) * 100;
}

//+------------------------------------------------------------------+
double GetCurrentProfitFactor()
{
   if(totalLoss == 0) return (totalProfit > 0) ? 99.9 : 1.0;
   return totalProfit / totalLoss;
}

//+------------------------------------------------------------------+
void OnTrade()
{
   if(!PositionSelectByTicket(positionTicket)) return;
   
   if(positionTicket > 0)
   {
      if(HistorySelectByPosition(positionTicket))
      {
         double profit = 0;
         datetime exitTime = 0;
         
         for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
         {
            ulong dealTicket = HistoryDealGetTicket(i);
            if(HistoryDealGetInteger(dealTicket, DEAL_POSITION_ID) == positionTicket)
            {
               profit += HistoryDealGetDouble(dealTicket, DEAL_PROFIT);
               exitTime = (datetime)HistoryDealGetInteger(dealTicket, DEAL_TIME);
            }
         }
         
         int histSize = ArraySize(tradeHistory);
         if(histSize > 0)
         {
            tradeHistory[histSize - 1].exitPrice = PositionGetDouble(POSITION_PRICE_CURRENT);
            tradeHistory[histSize - 1].profit = profit;
            tradeHistory[histSize - 1].wasWinner = (profit > 0);
            tradeHistory[histSize - 1].holdingTime = exitTime - tradeHistory[histSize - 1].timestamp;
            
            if(profit > 0)
               tradeHistory[histSize - 1].exitReason = "TP";
            else
               tradeHistory[histSize - 1].exitReason = "SL";
         }
         
         if(profit > 0)
         {
            totalWins++;
            totalProfit += profit;
         }
         else
         {
            totalLosses++;
            totalLoss += MathAbs(profit);
         }
         
         UpdateCurrentGeneFitness();
         
         string emoji = (profit > 0) ? "✅💰" : "❌📉";
         Print(emoji, " Trade cerrado - P&L: $", DoubleToString(profit, 2),
               " | Total: ", totalWins, "W / ", totalLosses, "L");
         
         if(EnableAlerts && SendPushAlerts && MathAbs(profit) > 200)
         {
            string msg = StringFormat("%s P&L: $%.2f | WR: %.1f%% | PF: %.2f",
                                      emoji, profit, GetCurrentWinRate(), GetCurrentProfitFactor());
            SendNotification(msg);
         }
      }
      
      positionTicket = 0;
      tp1Hit = false;
   }
}

//+------------------------------------------------------------------+
void UpdateCurrentGeneFitness()
{
   if(totalWins + totalLosses == 0) return;
   
   currentGene.tradesCount = totalWins + totalLosses;
   currentGene.winRate = GetCurrentWinRate();
   currentGene.profitFactor = GetCurrentProfitFactor();
   
   double netProfit = totalProfit - totalLoss;
   currentGene.fitness = netProfit * 0.4 +
                        currentGene.winRate * 0.35 +
                        currentGene.profitFactor * 25 * 0.25;
}

//+------------------------------------------------------------------+
void PrintFinalStatistics()
{
   Print("📊 === ESTADÍSTICAS FINALES ===");
   Print("   Total Trades: ", totalWins + totalLosses);
   Print("   Ganados: ", totalWins, " | Perdidos: ", totalLosses);
   Print("   Win Rate: ", DoubleToString(GetCurrentWinRate(), 2), "%");
   Print("   Profit Factor: ", DoubleToString(GetCurrentProfitFactor(), 2));
   Print("   Profit Total: $", DoubleToString(totalProfit, 2));
   Print("   Loss Total: $", DoubleToString(totalLoss, 2));
   Print("   Net: $", DoubleToString(totalProfit - totalLoss, 2));
   Print("   Max Drawdown: ", DoubleToString(maxDrawdown, 2), "%");
   Print("   Generaciones evolucionadas: ", currentGeneration);
}

//+------------------------------------------------------------------+
//| Funciones de Guardado/Carga                                       |
//+------------------------------------------------------------------+
bool SavePopulation()
{
   int handle = FileOpen("AI_Ultimate_Population.bin", FILE_WRITE | FILE_BIN);
   if(handle == INVALID_HANDLE) return false;
   
   FileWriteInteger(handle, GenerationSize);
   FileWriteInteger(handle, currentGeneration);
   
   for(int i = 0; i < GenerationSize; i++)
   {
      FileWriteInteger(handle, genePopulation[i].lookbackPeriod);
      FileWriteDouble(handle, genePopulation[i].minRange);
      FileWriteDouble(handle, genePopulation[i].stopLossMultiplier);
      FileWriteDouble(handle, genePopulation[i].takeProfitMultiplier1);
      FileWriteDouble(handle, genePopulation[i].takeProfitMultiplier2);
      FileWriteDouble(handle, genePopulation[i].partialClosePercent);
      FileWriteInteger(handle, genePopulation[i].atrPeriod);
      FileWriteDouble(handle, genePopulation[i].atrMultiplier);
      FileWriteInteger(handle, genePopulation[i].maPeriod);
      FileWriteDouble(handle, genePopulation[i].volumeMultiplier);
      FileWriteDouble(handle, genePopulation[i].aggressiveness);
      FileWriteInteger(handle, genePopulation[i].maxTradesPerDay);
      FileWriteDouble(handle, genePopulation[i].dynamicStopMultiplier);
      FileWriteInteger(handle, genePopulation[i].timeBasedStopMinutes);
      FileWriteDouble(handle, genePopulation[i].fitness);
   }
   
   FileClose(handle);
   return true;
}

//+------------------------------------------------------------------+
bool LoadPopulation()
{
   int handle = FileOpen("AI_Ultimate_Population.bin", FILE_READ | FILE_BIN);
   if(handle == INVALID_HANDLE) return false;
   
   int size = FileReadInteger(handle);
   currentGeneration = FileReadInteger(handle);
   ArrayResize(genePopulation, size);
   
   for(int i = 0; i < size; i++)
   {
      genePopulation[i].lookbackPeriod = FileReadInteger(handle);
      genePopulation[i].minRange = FileReadDouble(handle);
      genePopulation[i].stopLossMultiplier = FileReadDouble(handle);
      genePopulation[i].takeProfitMultiplier1 = FileReadDouble(handle);
      genePopulation[i].takeProfitMultiplier2 = FileReadDouble(handle);
      genePopulation[i].partialClosePercent = FileReadDouble(handle);
      genePopulation[i].atrPeriod = FileReadInteger(handle);
      genePopulation[i].atrMultiplier = FileReadDouble(handle);
      genePopulation[i].maPeriod = FileReadInteger(handle);
      genePopulation[i].volumeMultiplier = FileReadDouble(handle);
      genePopulation[i].aggressiveness = FileReadDouble(handle);
      genePopulation[i].maxTradesPerDay = FileReadInteger(handle);
      genePopulation[i].dynamicStopMultiplier = FileReadDouble(handle);
      genePopulation[i].timeBasedStopMinutes = FileReadInteger(handle);
      genePopulation[i].fitness = FileReadDouble(handle);
   }
   
   FileClose(handle);
   return true;
}

//+------------------------------------------------------------------+
void SaveTradeHistory()
{
   int handle = FileOpen("AI_Ultimate_History.bin", FILE_WRITE | FILE_BIN);
   if(handle == INVALID_HANDLE) return;
   
   int size = MathMin(ArraySize(tradeHistory), LearningMemory);
   FileWriteInteger(handle, size);
   
   int start = MathMax(0, ArraySize(tradeHistory) - size);
   for(int i = start; i < ArraySize(tradeHistory); i++)
   {
      FileWriteLong(handle, tradeHistory[i].timestamp);
      FileWriteDouble(handle, tradeHistory[i].entryPrice);
      FileWriteDouble(handle, tradeHistory[i].exitPrice);
      FileWriteDouble(handle, tradeHistory[i].profit);
      FileWriteInteger(handle, tradeHistory[i].direction);
      FileWriteInteger(handle, tradeHistory[i].wasWinner ? 1 : 0);
      FileWriteDouble(handle, tradeHistory[i].atrAtEntry);
      FileWriteInteger(handle, tradeHistory[i].hourOfDay);
   }
   
   FileClose(handle);
}

//+------------------------------------------------------------------+
void LoadTradeHistory()
{
   int handle = FileOpen("AI_Ultimate_History.bin", FILE_READ | FILE_BIN);
   if(handle == INVALID_HANDLE) return;
   
   int size = FileReadInteger(handle);
   ArrayResize(tradeHistory, size);
   
   for(int i = 0; i < size; i++)
   {
      tradeHistory[i].timestamp = FileReadLong(handle);
      tradeHistory[i].entryPrice = FileReadDouble(handle);
      tradeHistory[i].exitPrice = FileReadDouble(handle);
      tradeHistory[i].profit = FileReadDouble(handle);
      tradeHistory[i].direction = FileReadInteger(handle);
      tradeHistory[i].wasWinner = (FileReadInteger(handle) == 1);
      tradeHistory[i].atrAtEntry = FileReadDouble(handle);
      tradeHistory[i].hourOfDay = FileReadInteger(handle);
   }
   
   FileClose(handle);
}

//+------------------------------------------------------------------+
void SaveNeuralNetwork()
