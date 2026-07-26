#ifndef LPR_OBSERVATORY_CHART_DEBUG_MQH
#define LPR_OBSERVATORY_CHART_DEBUG_MQH

// Visual debug — research overlays only, no trading objects.

#define LPR_PREFIX "LPR_OBS_"

class CChartDebug
  {
private:
   string m_symbol;

public:
   void Init(const string symbol) { m_symbol = symbol; }

   void Clear()
     {
      ObjectsDeleteAll(0, LPR_PREFIX);
     }

   void DrawPivot(const double pivot)
     {
      DrawHLine(LPR_PREFIX + "PIVOT", pivot, clrGold, "Pivot");
     }

   void DrawZones(const double s1, const double s2, const double r1, const double r2)
     {
      DrawHLine(LPR_PREFIX + "S1", s1, clrDodgerBlue, "S1");
      DrawHLine(LPR_PREFIX + "S2", s2, clrDodgerBlue, "S2");
      DrawHLine(LPR_PREFIX + "R1", r1, clrOrangeRed, "R1");
      DrawHLine(LPR_PREFIX + "R2", r2, clrOrangeRed, "R2");
     }

   void DrawAdrPips(const double adr) { DrawLabel(LPR_PREFIX + "ADR", "ADR: " + DoubleToString(adr, 1) + " pip", 10, 20); }
   void DrawSession(const string session) { DrawLabel(LPR_PREFIX + "SESSION", "Session: " + session, 10, 40); }
   void DrawTouchCounter(const int touches) { DrawLabel(LPR_PREFIX + "TOUCHES", "Touches: " + IntegerToString(touches), 10, 60); }
   void SetResearchStatus(const string status) { DrawLabel(LPR_PREFIX + "STATUS", "Research: " + status, 10, 80); }

private:
   void DrawHLine(const string name, const double price, const color clr, const string label)
     {
      if(ObjectFind(0, name) < 0)
         ObjectCreate(0, name, OBJ_HLINE, 0, 0, price);
      ObjectSetDouble(0, name, OBJPROP_PRICE, price);
      ObjectSetInteger(0, name, OBJPROP_COLOR, clr);
      ObjectSetString(0, name, OBJPROP_TEXT, label);
     }

   void DrawLabel(const string name, const string text, const int x, const int y)
     {
      if(ObjectFind(0, name) < 0)
         ObjectCreate(0, name, OBJ_LABEL, 0, 0, 0);
      ObjectSetInteger(0, name, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, name, OBJPROP_XDISTANCE, x);
      ObjectSetInteger(0, name, OBJPROP_YDISTANCE, y);
      ObjectSetString(0, name, OBJPROP_TEXT, text);
      ObjectSetInteger(0, name, OBJPROP_COLOR, clrWhite);
     }
  };

#endif
