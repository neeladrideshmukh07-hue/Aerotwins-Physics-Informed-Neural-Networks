
import React from "react";
import { useRotor } from "./RotorContext";

const specifications = {
    bladeCount: 6,
    rotorDiameter: 5.50,
    bladeLength: 2.45,
    hubDiameter: 0.86,
    hubThickness: 0.48,
    rotationAxis: "Y-axis",
};

export default function TurbineInfo() {
    const { isRunning, speed } = useRotor();

    // Angular velocity in radians per second
    const angularVelocity = isRunning ? speed : 0;

    // Convert radians per second into RPM
    const rpm = (angularVelocity * 60) / (2 * Math.PI);

    const isRotating = isRunning && speed > 0;

    return (
        <div className="turbine-info">

            <div className="info-header">
                <span>TURBINE INFORMATION</span>
                <span className="info-indicator">LIVE</span>
            </div>

            <div className="info-title">
                WIND TURBINE ROTOR
            </div>

            {/* GENERAL INFORMATION */}

            <div className="info-row">
                <span>Component</span>
                <strong>Rotor Assembly</strong>
            </div>

            <div className="info-row">
                <span>Blade Count</span>
                <strong>{specifications.bladeCount}</strong>
            </div>

            <div className="info-row">
                <span>Rotor Status</span>
                <strong className={isRotating ? "status-running" : "status-stopped"}>
                    {isRotating ? "RUNNING" : "STOPPED"}
                </strong>
            </div>

            <div className="info-divider" />

            {/* MATERIAL DETAILS */}

            <div className="info-section-title">
                MATERIAL DETAILS
            </div>

            <div className="info-row">
                <span>Hub Material</span>
                <strong>Graphite</strong>
            </div>

            <div className="info-row">
                <span>Blade Finish</span>
                <strong>Light Gray</strong>
            </div>

            <div className="info-divider" />

            {/* TECHNICAL SPECIFICATIONS */}

            <div className="info-section-title">
                TECHNICAL SPECIFICATIONS
            </div>

            <div className="info-row">
                <span>Rotor Diameter</span>
                <strong>{specifications.rotorDiameter.toFixed(2)} units</strong>
            </div>

            <div className="info-row">
                <span>Blade Length</span>
                <strong>{specifications.bladeLength.toFixed(2)} units</strong>
            </div>

            <div className="info-row">
                <span>Hub Diameter</span>
                <strong>{specifications.hubDiameter.toFixed(2)} units</strong>
            </div>

            <div className="info-row">
                <span>Hub Thickness</span>
                <strong>{specifications.hubThickness.toFixed(2)} units</strong>
            </div>

            <div className="info-row">
                <span>Rotation Axis</span>
                <strong>{specifications.rotationAxis}</strong>
            </div>

            <div className="info-row">
                <span>Configuration</span>
                <strong>6-Blade Rotor</strong>
            </div>

            <div className="info-divider" />

            {/* ROTATION ANALYSIS */}

            <div className="info-section-title">
                ROTATION ANALYSIS
            </div>

            <div className="info-row">
                <span>Angular Velocity</span>
                <strong>
                    {angularVelocity.toFixed(2)} rad/s
                </strong>
            </div>

            <div className="info-row">
                <span>Rotor Speed</span>
                <strong>
                    {rpm.toFixed(2)} RPM
                </strong>
            </div>

            <div className="info-row">
                <span>Rotation Direction</span>
                <strong>
                    {isRotating ? "POSITIVE Y-AXIS" : "STATIONARY"}
                </strong>
            </div>

            <div className="info-row">
                <span>Operating Status</span>
                <strong className={isRotating ? "status-running" : "status-stopped"}>
                    {isRotating ? "ACTIVE" : "INACTIVE"}
                </strong>
            </div>

        </div>
    );
}
