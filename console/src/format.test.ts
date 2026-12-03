import { describe, expect, it } from "vitest";
import { formatLift, formatRungs, reconCsv, sgd, waterfallCsv, waterfallHeadline } from "./format";

describe("waterfall view-model", () => {
  it("labels rungs and formats SGD minors", () => {
    const views = formatRungs([
      { name: "gross", minor: 8800, running_minor: 8800 },
      { name: "platform_commission", minor: 650, running_minor: 8150 },
      { name: "net_payout", minor: 4110, running_minor: 4110 },
    ]);
    expect(views[0].kind).toBe("gross");
    expect(views[1].kind).toBe("fee");
    expect(views[2].kind).toBe("net");
    expect(views[1].name).toBe("platform commission");
    expect(sgd(33641)).toContain("336.41");
    expect(
      waterfallHeadline({
        order_id: "SP1",
        channel: "shopee",
        currency: "SGD",
        net_minor: 4110,
        rungs: [],
      }),
    ).toContain("shopee");
  });
});

describe("lift view-model", () => {
  it("marks a CI that excludes zero as decisive", () => {
    const view = formatLift({
      lift: 8.2,
      relative_lift: 0.16,
      se: 0.4,
      ci_low: 7.4,
      ci_high: 9.0,
      crosses_zero: false,
      treatment_mean: 58,
      control_mean: 50,
    });
    expect(view.decisive).toBe(true);
    expect(view.point).toBe("8.200");
  });
});

describe("csv export", () => {
  it("emits a waterfall header and every payout", () => {
    const csv = waterfallCsv([
      {
        order_id: "SP1",
        channel: "shopee",
        currency: "SGD",
        net_minor: 4110,
        fees_minor: 1310,
        captured_date: "2026-06-13",
        rungs: [],
      },
    ]);
    expect(csv.split("\n")[0]).toContain("order_id");
    expect(csv).toContain("SP1");
    expect(csv).toContain("4110");
  });

  it("emits recon contribution columns", () => {
    const csv = reconCsv([
      {
        date: "2026-06-13",
        channel: "meta",
        spend_minor: 5600,
        gmv_minor: 0,
        net_payout_minor: 0,
        fees_minor: 0,
        contribution_minor: -5600,
        mer: 0,
        unexplained_minor: 0,
      },
    ]);
    expect(csv).toContain("contribution_minor");
    expect(csv).toContain("-5600");
  });
});
