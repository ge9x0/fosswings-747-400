// Ekzekutohet nga prova/ekrani.js në kontekstin e CDU-së së vërtetë me SimVar prove.
module.exports = async function testVnav() {
    const screen = window.SCR, cdu = document.querySelector("wtb748-cdu").fsInstrument;
    const check = (v, msg) => { if (!v) throw Error(msg); };
    await screen.navigateTo("/vnav");
    screen.router.setSubpage(2);
    const page = screen.currentlyDisplayedPage, plan = page.perfPlan;
    const cruise = () => page.render()[1];
    const lrc = cruise()[12][1];
    check(await lrc.options.onSelected(""), "LRC nuk u pranua");
    check(plan.b744Lrc.get() && cruise()[3][0] === " LRC SPD", "Etiketa LRC");
    const manager = cdu.speedManager, active = manager.performancePlan;
    const initial = plan.speedCruiseSelectMach.get();
    // Lidhim menaxherin me një plan prove të pavarur nga ACT/MOD.
    const copy = PerformancePlanUtils.createPlanFromDefinitions();
    PerformancePlanUtils.deserializeInto(PerformancePlanUtils.serialize(plan.speedCruiseMode.targetPlan), copy);
    const test = Object.create(manager);
    test.performancePlan = copy;
    test.grossWeight = { get: () => 810000 };
    test.updateData();
    const changed = copy.speedCruiseSelectMach.get();
    const expected = Math.round(manager.engineData.getLongRangeCruiseMach(810000, 35000) * 1000) / 1000;
    check(changed === expected && changed !== initial, "LRC nuk ndjek peshën");
    copy.cruiseAltitude.set(31000);
    test.updateData();
    check(copy.speedCruiseSelectMach.get() === Math.round(manager.engineData.getLongRangeCruiseMach(810000, 31000) * 1000) / 1000, "LRC nuk ndjek lartësinë");
    check(manager.performancePlan === active, "Ndryshoi plani aktiv");
    page.onCruiseSpeedModified(null, .812);
    check(!plan.b744Lrc.get() && plan.speedCruiseSelectMach.get() === .812, "Zgjedhja manuale");
    const A = AltitudeRestrictionType, C = VerticalFlightPhase.Climb;
    const legs = [A.At, A.At, A.AtOrAbove, A.AtOrBelow, A.At, A.At, A.Between, A.At].map((altDesc, i) => ({
        flags: i === 7 ? LegDefinitionFlags.MissedApproach : 0,
        verticalData: { altDesc, phase: i === 5 ? VerticalFlightPhase.Descent : C, altitude1: (i === 4 ? 8000 : 4000) * .3048, altitude2: 900, speed: 220 }
    }));
    const probe = Object.create(page), changes = [];
    let mcp = 8000;
    probe.mcpAlt = { get: () => mcp };
    probe.fms = Object.create(page.fms);
    probe.fms.isRouteActivated = () => true;
    probe.fms.getPlanForFmcRender = () => ({ activeLateralLeg: 1, length: legs.length, tryGetLeg: i => legs[i] });
    probe.fms.setUserConstraint = (i, patch) => { changes.push(i); Object.assign(legs[i].verticalData, patch); return true; };
    probe.invalidate = () => {};
    probe.b744ClbDir = null;
    const field = probe.render()[0][12][1];
    mcp = 3000;
    check(!await field.options.onSelected("") && !changes.length, "MCP i ndryshuar");
    mcp = 8000;
    check(await field.options.onSelected("") && changes.join() === "1,3,6", "Kufizimet CLB DIR " + changes);
    check(legs.every(l => l.verticalData.speed === 220) && !probe.render()[0][12][1], "Shpejtësia ose prompti");
    return { initial, changed, changes };
};
