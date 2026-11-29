import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import ca.bc.gov.nrs.vdyp.ecore.model.v1.Parameters;
import ca.bc.gov.nrs.vdyp.ecore.model.v1.ProjectionRequestKind;
import ca.bc.gov.nrs.vdyp.ecore.projection.ProjectionRunner;
import ca.bc.gov.nrs.vdyp.ecore.utils.ParameterNames;

/**
 * Minimal headless VDYP7 forward projection from the two HCSV input files.
 *
 * Usage: RunHcsv <polygons.csv> <layers.csv> <out.csv> <ageStart> <ageEnd> <ageIncrement>
 */
public class RunHcsv {

	public static void main(String[] args) throws Exception {
		if (args.length != 6) {
			System.err.println(
					"usage: RunHcsv <polygons.csv> <layers.csv> <out.csv> <ageStart> <ageEnd> <ageIncrement>"
			);
			System.exit(2);
		}
		Path polygons = Path.of(args[0]);
		Path layers = Path.of(args[1]);
		Path output = Path.of(args[2]);
		int ageStart = Integer.parseInt(args[3]);
		int ageEnd = Integer.parseInt(args[4]);
		int ageIncrement = Integer.parseInt(args[5]);

		Parameters params = new Parameters() //
				.ageStart(ageStart) //
				.ageEnd(ageEnd) //
				.ageIncrement(ageIncrement) //
				.outputFormat(Parameters.OutputFormat.CSV_YIELD_TABLE) //
				.selectedExecutionOptions(
						List.of(
								Parameters.ExecutionOption.FORWARD_GROW_ENABLED,
								Parameters.ExecutionOption.DO_INCLUDE_AGE_ROWS_IN_YIELD_TABLE,
								Parameters.ExecutionOption.DO_INCLUDE_YEAR_ROWS_IN_YIELD_TABLE,
								Parameters.ExecutionOption.DO_INCLUDE_POLYGON_RECORD_ID_IN_YIELD_TABLE,
								Parameters.ExecutionOption.DO_SUMMARIZE_PROJECTION_BY_LAYER,
								Parameters.ExecutionOption.DO_INCLUDE_PROJECTED_MOF_VOLUMES,
								Parameters.ExecutionOption.DO_INCLUDE_SPECIES_PROJECTION,
								Parameters.ExecutionOption.DO_INCLUDE_COLUMN_HEADERS_IN_YIELD_TABLE,
								Parameters.ExecutionOption.DO_ENABLE_ERROR_LOGGING
						)
				);

		try (ProjectionRunner runner = new ProjectionRunner(ProjectionRequestKind.HCSV, "BENCH", params, false)) {
			Map<String, InputStream> streams = new HashMap<>();
			streams.put(ParameterNames.HCSV_POLYGON_INPUT_DATA, Files.newInputStream(polygons));
			streams.put(ParameterNames.HCSV_LAYERS_INPUT_DATA, Files.newInputStream(layers));
			runner.run(streams);
			Path yieldTable = runner.getContext().getExecutionFolder().resolve("Output_YldTbl.csv");
			System.err.println("executionFolder=" + runner.getContext().getExecutionFolder());
			System.err.println(
					"processed=" + runner.getLastRunPolygonsProcessed() + " skipped="
							+ runner.getLastRunPolygonsSkipped()
			);
			System.err.println("ERRORS:\n" + new String(runner.getErrorStream().readAllBytes()));
			Files.copy(yieldTable, output, StandardCopyOption.REPLACE_EXISTING);
		}
	}
}
