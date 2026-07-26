#property copyright "LPR Framework"
#property version   "2.00"
#property strict

// M2 Market Observatory — OBSERVE ONLY. No OrderSend. No trading.

#include <LPR/Core/Version.mqh>
#include <LPR/Core/Types.mqh>
#include <LPR/Observatory/ObservatoryState.mqh>
#include <LPR/Observatory/ChartDebug.mqh>

input string InpSymbol = "EURUSD";
input double InpZoneWidthAdrFraction = 0.15;
input int    InpAdrLookback = 20;

CObservatoryState g_obs;
CChartDebug       g_chart;

int OnInit()
  {
   Print("LPR Market Observatory M2 — NO TRADING — version ", LPR_FRAMEWORK_VERSION);
   g_obs.Init(InpSymbol, InpZoneWidthAdrFraction, InpAdrLookback);
   g_chart.Init(InpSymbol);
   g_chart.SetResearchStatus("OBSERVING");
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   g_chart.Clear();
   g_chart.SetResearchStatus("RUN_COMPLETE");
  }

void OnTick()
  {
   // Observation only — update levels, detect touches, draw debug objects
   g_obs.OnTick();
   g_chart.DrawPivot(g_obs.Pivot());
   g_chart.DrawZones(g_obs.S1(), g_obs.S2(), g_obs.R1(), g_obs.R2());
   g_chart.DrawAdrPips(g_obs.AdrPips());
   g_chart.DrawSession(g_obs.SessionName());
   g_chart.DrawTouchCounter(g_obs.TotalTouches());
   g_chart.SetResearchStatus(g_obs.StatusText());
  }
