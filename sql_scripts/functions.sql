CREATE OR REPLACE FUNCTION train_travel.calculate_travel_time(distance double precision, accel_rate double precision,
                                                              decel_rate double precision,
                                                              vmax double precision) RETURNS double precision
    LANGUAGE plpgsql
AS
$$
DECLARE
    t1      double precision;
    t2      double precision;
    v1      double precision;
    tmax    double precision;
    s       double precision;
    tcruise double precision;
BEGIN
    -- https://math.stackexchange.com/questions/2039363/time-taken-to-traverse-distance-respecting-acceleration-and-decceleration

    -- Calculate time to accelerate to Vmax
    t1 := SQRT((2 * distance) / accel_rate * (1 - (accel_rate / decel_rate)));

    -- Calculate time to decelerate to 0
    t2 := -(accel_rate / decel_rate) * t1;

    -- Calculate speed after accelerating for time t1
    v1 := accel_rate * t1;

    -- Check if V1 is less than Vmax
    IF v1 < vmax THEN
        RETURN t1 + t2;
    ELSE
        tmax := vmax / accel_rate;
        s := (1 / 2) * accel_rate * (POWER(tmax, 2)) * (1 - (accel_rate / decel_rate));
        tcruise = (distance - s) / vmax;
        RETURN tmax * (1 - (accel_rate / decel_rate)) + tcruise;
    END IF;
END;
$$;

COMMENT ON FUNCTION calculate_travel_time(double precision, double precision, double precision, double precision) IS 'distance - m, accel_rate - m/s^2, decel_rate - m/s^2 (NEGATIVE), vmax - m/s';
