#ifndef LPR_OBSERVATORY_STATE_MQH
#define LPR_OBSERVATORY_STATE_MQH

// M2 observatory state — simplified pivot/zone observation without OrderSend.

class CObservatoryState
  {
private:
   string   m_symbol;
   double   m_pivot;
   double   m_s1, m_s2, m_r1, m_r2;
   double   m_adr_pips;
   int      m_touches;
   string   m_session;
   string   m_status;

public:
   CObservatoryState(): m_pivot(0), m_s1(0), m_s2(0), m_r1(0), m_r2(0),
                        m_adr_pips(0), m_touches(0), m_session("—"), m_status("IDLE") {}

   void Init(const string symbol, const double zoneWidthFraction, const int adrLookback)
     {
      m_symbol = symbol;
      m_status = "OBSERVING";
      ComputeDailyLevels();
     }

   void OnTick()
     {
      DetectTouches();
     }

   double Pivot() const { return m_pivot; }
   double S1() const { return m_s1; }
   double S2() const { return m_s2; }
   double R1() const { return m_r1; }
   double R2() const { return m_r2; }
   double AdrPips() const { return m_adr_pips; }
   int TotalTouches() const { return m_touches; }
   string SessionName() const { return m_session; }
   string StatusText() const { return m_status; }

private:
   void ComputeDailyLevels()
     {
      double priorHigh  = iHigh(m_symbol, PERIOD_D1, 1);
      double priorLow   = iLow(m_symbol, PERIOD_D1, 1);
      double priorClose = iClose(m_symbol, PERIOD_D1, 1);
      m_pivot = (priorHigh + priorLow + priorClose) / 3.0;
      m_r1 = 2.0 * m_pivot - priorLow;
      m_s1 = 2.0 * m_pivot - priorHigh;
      m_r2 = m_pivot + (priorHigh - priorLow);
      m_s2 = m_pivot - (priorHigh - priorLow);
      m_adr_pips = (priorHigh - priorLow) / SymbolInfoDouble(m_symbol, SYMBOL_POINT) / 10.0;
      m_session = "London";
     }

   void DetectTouches()
     {
      double bid = SymbolInfoDouble(m_symbol, SYMBOL_BID);
      double band = m_adr_pips * 0.15 * SymbolInfoDouble(m_symbol, SYMBOL_POINT) * 10.0 / 2.0;
      if(MathAbs(bid - m_s1) <= band || MathAbs(bid - m_s2) <= band ||
         MathAbs(bid - m_r1) <= band || MathAbs(bid - m_r2) <= band)
         m_touches++;
     }
  };

#endif
