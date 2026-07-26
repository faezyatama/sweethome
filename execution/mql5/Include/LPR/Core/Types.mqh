#ifndef LPR_CORE_TYPES_MQH
#define LPR_CORE_TYPES_MQH

// Domain type definitions only — no computation (M0 bootstrap).

enum ENUM_LPR_ORDER_TYPE
  {
   LPR_ORDER_LIMIT = 0,
   LPR_ORDER_MARKET = 1
  };

enum ENUM_LPR_TRADE_DIRECTION
  {
   LPR_DIRECTION_LONG = 0,
   LPR_DIRECTION_SHORT = 1,
   LPR_DIRECTION_FLAT = 2
  };

enum ENUM_LPR_ZONE_TYPE
  {
   LPR_ZONE_UPPER = 0,
   LPR_ZONE_LOWER = 1,
   LPR_ZONE_PIVOT = 2
  };

struct LPR_Price
  {
   double            value;
   string            symbol;
   int               digits;
  };

struct LPR_PivotLevel
  {
   datetime          session_date;
   string            symbol;
   LPR_Price         pivot;
   LPR_Price         prior_high;
   LPR_Price         prior_low;
   LPR_Price         prior_close;
  };

struct LPR_ADRValue
  {
   datetime          date;
   string            symbol;
   double            value;
   int               lookback_days;
   string            method;
  };

struct LPR_LiquidityZone
  {
   ENUM_LPR_ZONE_TYPE zone_type;
   LPR_Price         lower_bound;
   LPR_Price         upper_bound;
   double            pivot_distance_adr_fraction;
  };

#endif // LPR_CORE_TYPES_MQH
